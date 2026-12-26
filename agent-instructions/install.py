"""Install scoped user changes, record hashes and restore only unchanged managed paths."""

import argparse
import datetime
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import tomllib
from contextlib import contextmanager, nullcontext
from functools import cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
HOME = Path.home()
DEST = HOME / ".forge/team"
BACKUPS = HOME / ".forge/team-backups"
START = "<!-- DevForge team begin -->"
END = "<!-- DevForge team end -->"
UNCHECKED = object()  # None means the target must still be absent.


def digest(data):
    return None if data is None else hashlib.sha256(data).hexdigest()


def read(path):
    return path.read_bytes() if path.exists() else None


class ConcurrentEdit(ValueError):
    pass


def replace(staged, path, expected):
    if expected is not UNCHECKED and digest(read(path)) != expected:
        raise ConcurrentEdit("Concurrent edit preserved: " + str(path))
    os.replace(staged, path)


def write(path, data, *, expected=UNCHECKED):
    path.parent.mkdir(exist_ok=True, parents=True)
    temp = tempfile.NamedTemporaryFile(dir=path.parent, delete=False)
    try:
        with temp:
            temp.write(data)
        replace(temp.name, path, expected)
    except BaseException:
        Path(temp.name).unlink(missing_ok=True)
        raise


def managed(source, content):
    if START in source:
        before, rest = source.split(START, 1)
        if END not in rest:
            raise ValueError("Damaged managed block")
        after = rest.split(END, 1)[1]
        return before + START + "\n" + content.strip() + "\n" + END + after
    return (
        (source.rstrip() + "\n\n" if source.strip() else "")
        + START
        + "\n"
        + content.strip()
        + "\n"
        + END
        + "\n"
    )


def changes():
    paths = {}
    snapshot = cache(read)

    def text(path):
        return (snapshot(path) or b"").decode("utf-8-sig").replace("\r\n", "\n").replace("\r", "\n")

    def put(path, data):
        if data is None:
            raise ValueError("Missing install source for " + str(path))
        if isinstance(data, str):
            data = data.encode()
        if path.is_symlink() or not path.resolve().is_relative_to(HOME.resolve()):
            raise ValueError("Unsafe target " + str(path))
        before = snapshot(path)
        if before != data:
            paths[path] = (before, data)

    for name in [
        "limits.py",
        "team.py",
        "provider.py",
        "claude_usage.py",
        "guard.py",
        "memory.py",
        "benchmark.py",
        "memoryforge.md",
    ]:
        put(DEST / name, snapshot(HERE / name))
    runbook = snapshot(REPO / ".agent/skills/AgentForge/references/t3-team.md")
    put(DEST / "t3-team.md", runbook)
    for f in (REPO / ".agent/rules").glob("*.md"):
        local = HOME / ".claude/rules" / f.name
        put(DEST / "rules" / f.name, snapshot(local) or snapshot(f))
    core = text(HERE / "shared-core.md")

    def adapter(name):
        return core + "\n" + text(HERE / (name + ".md"))

    for name in [".codex", ".codex_second", ".codex_third"]:
        p = HOME / name / "AGENTS.md"
        if not p.parent.is_dir():
            raise ValueError("Missing account home")
        put(p, managed(text(p), adapter("codex")))
    p = HOME / ".claude/CLAUDE.md"
    original = text(p)
    marker = "<!-- BEGIN GLOBAL WORKFLOW: DevForge + Sonnet/Haiku -->"
    if marker in original:
        left, right = original.split(marker, 1)
        original = (
            left
            + right.split("<!-- END GLOBAL WORKFLOW: DevForge + Sonnet/Haiku -->", 1)[1]
        )
    put(p, managed(original, adapter("claude")))
    for file, old, new in [
        (
            "sonnet-implementer",
            "A separate Sonnet reviewer must inspect the completed diff.",
            "The parent selects review according to risk.",
        ),
        (
            "sonnet-reviewer",
            "Required after Sonnet implementation; read-only.",
            "Use for independent review when selected by the parent. Read-only.",
        ),
    ]:
        f = HOME / ".claude/agents" / (file + ".md")
        put(
            f,
            text(f)
            .replace(old, new)
            .replace(
                "and assigns the independent reviewer",
                "and selects any independent reviewer",
            ),
        )
    gem = HOME / ".gemini/GEMINI.md"
    old = text(gem)
    if (
        old.startswith("# MANDATORY SYSTEM OVERRIDE:")
        and "consult_gemini_web_pro" in old.splitlines()[0]
    ):
        prefix, separator, body = old.partition("\n\n")
        if not separator or not prefix.splitlines()[-1].startswith(
            "4. Apply Output Strictly:"
        ):
            raise ValueError("Unknown bridge header, preserve for manual inspection")
        old = body
    old = old.replace("Report only:", "For routine changes report:")
    if (
        digest(snapshot(gem))
        == "d3bcc4d8743adb864177398136befe142d7294195ce70c22157a7a745ce20625"
    ):
        put(DEST / "gemini-engineering.md", old)
        old = "For engineering, graph discovery and verification read ~/.forge/team/gemini-engineering.md. Direct Gemini sessions work locally unless explicitly asked to coordinate.\n"
    new = managed(old, adapter("antigravity"))
    for mirror in (HOME / ".t3/userdata/providers/antigravity").glob("*/GEMINI.md"):
        if text(mirror) in (text(gem), old):
            put(mirror, new)
        elif text(mirror) != new:
            raise ValueError("Divergent T3 Gemini copy. Preserve and inspect.")
    put(gem, new)
    for root in [HOME / ".codex/skills", HOME / ".claude/skills"]:
        for skill, heading in [
            ("AutoForge", "## Delegation boundary"),
            ("AgentForge", "## Routing"),
        ]:
            file = root / skill / "SKILL.md"
            src = text(file)
            canonical = text(REPO / ".agent/skills" / skill / "SKILL.md")
            sentence = canonical.split(heading + "\n\n", 1)[1].split("\n", 1)[0]
            if heading not in src or "T3" not in sentence:
                raise ValueError("Missing routing anchor")
            if sentence not in src:
                put(file, src.replace(heading, heading + "\n\n" + sentence, 1))
        put(root / "AgentForge/references/t3-team.md", runbook)

    # The admission check is scoped to T3 delegation, never normal editing tools.
    def command(name):
        return subprocess.list2cmdline([sys.executable, str(DEST / name)])

    p = HOME / ".claude/settings.json"
    settings = json.loads(text(p))
    hooks = settings.setdefault("hooks", {}).setdefault("PreToolUse", [])
    entry = {
        "matcher": "^(mcp__t3[-_]code(_direct)?__)?delegate_task$",
        "hooks": [{"type": "command", "command": command("guard.py"), "timeout": 8}],
    }

    def add_guard(items):
        # Update in place: a second guard would deny the one-shot admission.
        for item in items:
            if item.get("hooks") == entry["hooks"]:
                item.update(entry)
                return
        items.append(entry)

    add_guard(hooks)
    settings.setdefault(
        "statusLine", {"type": "command", "command": command("team.py") + " statusline"}
    )
    put(p, json.dumps(settings, ensure_ascii=False, indent=2) + "\n")
    p = HOME / ".codex/config.toml"
    src = text(p)
    for shadow in (".codex_second", ".codex_third"):
        target = HOME / shadow / "hooks.json"
        payload = json.loads(text(target) or "{}")
        pre = payload.setdefault("hooks", {}).setdefault("PreToolUse", [])
        if entry not in pre:
            add_guard(pre)
            put(target, json.dumps(payload, indent=2) + "\n")
    if "# DevForge team guard" not in src:
        src = (
            src.rstrip()
            + '\n\n# DevForge team guard\n[[hooks.PreToolUse]]\nmatcher = "^((mcp__)?t3_code(_direct)?__)?delegate_task$"\n[[hooks.PreToolUse.hooks]]\ntype = "command"\ncommand = '
            + json.dumps(command("guard.py"))
            + "\ntimeout = 8\n"
        )
        tomllib.loads(src)
        put(p, src)
    return paths


@contextmanager
def install_lock():
    BACKUPS.mkdir(parents=True, exist_ok=True)
    # OS locks are released even if the installer is interrupted.
    with (BACKUPS / ".install.lock").open("a+b") as lock:
        lock.seek(0)
        if os.name == "nt":
            import msvcrt
            msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield


def restore(folder):
    with install_lock():
        if folder.resolve().parent != BACKUPS.resolve():
            raise ValueError("Expected a named team backup")
        rollback(folder, json.loads((folder / "manifest.json").read_text()))


def rollback(folder, rows):
    conflicts = []
    for row in reversed(rows):
        try:
            path = HOME / row["path"]
            if not path.resolve().is_relative_to(HOME.resolve()):
                raise ValueError("Out of scope")
            now = digest(read(path))
            # A pending replace may have finished. Only the hashes establish which
            # side of the replace survived, including for legacy manifest entries.
            if now == row["before"]:
                continue
            if now != row["after"]:
                raise ValueError("Concurrent edit preserved: " + str(path))
            if row["before"] is None:
                path.unlink()
            elif row.get("link"):
                link = Path(row["link"])
                if digest(read(link)) != row["before"]:
                    raise ValueError("Original linked file changed")
                tmp = path.with_suffix(".restore-link")
                os.link(link, tmp)
                try:
                    replace(tmp, path, row["after"])
                except BaseException:
                    tmp.unlink(missing_ok=True)
                    raise
            else:
                content = (folder / row["copy"]).read_bytes()
                if digest(content) != row["before"]:
                    raise ValueError("Damaged backup")
                write(path, content, expected=row["after"])
        except (ValueError, OSError) as error:
            conflicts.append(str(error))
    if conflicts:
        raise ValueError(" | ".join(conflicts))


def apply(paths):
    with install_lock():
        return apply_locked(paths)


def apply_locked(paths):
    folder = BACKUPS / datetime.datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    folder.mkdir(parents=True)
    rows = []
    for i, (p, (old, new)) in enumerate(paths.items()):
        row = dict(
            path=p.relative_to(HOME).as_posix(),
            before=digest(old),
            after=digest(new),
            copy=str(i),
        )
        if old is not None:
            if p.stat().st_nlink > 1:
                links = subprocess.check_output(
                    ["fsutil", "hardlink", "list", str(p)], text=True
                ).splitlines()
                row["link"] = next(
                    str(Path(p.drive + link))
                    for link in links
                    if Path(p.drive + link) != p
                )
            write(folder / str(i), old)
        rows.append(row)
    journal = []
    manifest = folder / "manifest.json"

    def save_manifest(entries):
        write(manifest, json.dumps(entries, indent=2).encode())

    save_manifest(journal)
    print("Backup", folder)
    try:
        for row, (path, (before, after)) in zip(rows, paths.items(), strict=True):
            if read(path) != before:
                raise ValueError("Changed since preview: " + str(path))
            row["status"] = "pending"
            save_manifest([*journal, row])
            journal.append(row)
            try:
                write(path, after, expected=row["before"])
            except ConcurrentEdit as error:
                # The pending replace never ran. Exclude it from rollback and recovery.
                journal.pop()
                save_manifest(journal)
                raise ValueError("Changed since preview: " + str(path)) from error
            if read(path) != after:
                raise OSError("Write verification failed")
            row["status"] = "applied"
            save_manifest(journal)
    except BaseException:
        rollback(folder, journal)
        raise
    return folder


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    opt = parser.add_mutually_exclusive_group()
    opt.add_argument("--apply", action="store_true")
    opt.add_argument("--restore", type=Path)
    a = parser.parse_args()
    if a.restore:
        restore(a.restore)
    else:
        with install_lock() if a.apply else nullcontext():
            plan = changes()
            for p, (old, new) in plan.items():
                print(p.relative_to(HOME), len(old or b""), "->", len(new))
            if a.apply and plan:
                apply_locked(plan)
                if changes():
                    raise RuntimeError("Installation verification failed")
