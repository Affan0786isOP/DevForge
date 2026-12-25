"""Private Markdown cache. Read immutable GitHub revisions; publish one reviewed file with blob CAS."""

import argparse
import base64
import json
import os
import re
import subprocess
import tempfile
from pathlib import Path

from limits import ROOT

GITHUB_HOST = "github.com"
REPO = "repos/Affan0786isOP/MemoryForge"
FILES = ("README.md", "PREFERENCES.md", "ABOUT.md", "GOALS.md", "PROJECTS.md")


SECRET = re.compile(
    r"(?i)github_pat_|gh[pousr]_|sk-[a-z0-9_-]{16,}|(?:AKIA|ASIA)[A-Z0-9]{16}"
    r"|AIza[\w-]{24,}|xox[baprs]-|glpat-|npm_[\w-]{16,}|hf_[\w-]{16,}"
    r"|-----BEGIN [^\r\n]*PRIVATE KEY|bearer\s+\S+"
    r'''|(?:password|passwd|api[_ -]?key|token|secret|access[_-]?key)['"]?\s*[:=]\s*\S+'''
)


def github(path, body=None):
    cmd = ["gh", "api", "--hostname", GITHUB_HOST, REPO + path]
    if body is not None:
        cmd += ["--method", "PUT", "--input", "-"]
    p = subprocess.run(
        cmd,
        capture_output=True,
        timeout=20,
        input=json.dumps(body).encode() if body is not None else None,
    )
    if p.returncode:
        raise RuntimeError(
            "GitHub unavailable or revision conflict. Preserve edits locally and refresh before retrying."
        )
    return json.loads(p.stdout)


def store(path, data):
    path.parent.mkdir(exist_ok=True, parents=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        f.write(data)
    os.replace(f.name, path)


def head():
    sha = github("/commits/HEAD")["sha"]
    if not re.fullmatch("[a-f0-9]{40}", sha):
        raise ValueError("Unexpected revision")
    return sha


def sync(names):
    sha = head()
    for name in names:
        if name not in FILES:
            raise ValueError("Unrecognized memory file")
        cache = ROOT / "memory" / sha / name
        if not cache.is_file() or not cache.with_suffix(".sha").is_file():
            doc = github("/contents/" + name + "?ref=" + sha)
            if doc["type"] != "file" or doc["encoding"] != "base64":
                raise ValueError("Expected Markdown")
            store(cache, base64.b64decode(doc["content"]))
            store(cache.with_suffix(".sha"), doc["sha"].encode())
        print(cache)
    return sha


def publish(name, revision, draft):
    if name not in FILES or not re.fullmatch("[a-f0-9]{40}", revision):
        raise ValueError("Invalid source")
    source = ROOT / "memory" / revision / name
    expected = source.with_suffix(".sha").read_text()
    contents = draft.read_bytes()
    if not contents.strip() or len(contents) > 200000 or b"\0" in contents:
        raise ValueError("Expected a nonempty Markdown draft")
    if contents == source.read_bytes():
        return
    if SECRET.search(contents.decode("utf8")):
        raise ValueError("Possible secret in draft")
    # No force/update retry. A changed target is always re-read and merged by the owner.
    if github("/contents/" + name + "?ref=" + head())["sha"] != expected:
        raise RuntimeError(
            "Concurrent update. Keep draft and reconcile against current file."
        )
    repo = github("")
    if (not isinstance(repo, dict) or repo.get("private") is not True
            or repo.get("visibility") != "private"
            or repo.get("full_name") != REPO.removeprefix("repos/")):
        raise RuntimeError("Expected the private MemoryForge repository on github.com")
    result = github(
        "/contents/" + name,
        {
            "message": "Update " + name,
            "sha": expected,
            "content": base64.b64encode(contents).decode(),
        },
    )
    if (
        github("/contents/" + name + "?ref=" + head())["sha"]
        != result["content"]["sha"]
    ):
        raise RuntimeError(
            "Recheck remote state; do not replay a possibly successful write"
        )
    print(result["commit"]["sha"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("files", nargs="*")
    parser.add_argument(
        "--publish-reviewed", nargs=2, metavar=("BASE_REVISION", "DRAFT")
    )
    args = parser.parse_args()
    if args.publish_reviewed:
        if len(args.files) != 1:
            parser.error("Expected one reviewed file")
        publish(args.files[0], args.publish_reviewed[0], Path(args.publish_reviewed[1]))
    else:
        print(sync(args.files))
