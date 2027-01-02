#!/usr/bin/env python3
"""Exercise the pinned runtime on isolated, synthetic upstream fixtures.

This checks tool integration, not agent behavior or a release speedup. The
argument is a checkout of the pinned upstream revision, already built with
`npm run build`. The reference ports below are DevForge-written fixtures.
"""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

PYTHON_PORT = {
    "native/squares.rs": """\
// SAFETY: nothing else linked into this library exports `squares`.
#[unsafe(no_mangle)]
pub extern "C" fn squares(n: i64) -> i64 {
    (0..n).map(|i| i * i).sum()
}
""",
    "native/build.py": '''\
"""Build the Rust library from the project root."""
import subprocess
import sys

library = "native/squares" + (".dll" if sys.platform == "win32" else ".so")
subprocess.run(["rustc", "--edition=2024", "-O", "--crate-type=cdylib", "native/squares.rs", "-o", library], check=True)
''',
    "kernel.py": """\
import ctypes
import os
import sys
from pathlib import Path

_library = None
if os.environ.get("FAST_ANYTHING_DISABLE") != "1":
    try:
        _name = "squares.dll" if sys.platform == "win32" else "squares.so"
        _library = ctypes.CDLL(str(Path(__file__).parent / "native" / _name))
        _library.squares.argtypes = [ctypes.c_int64]
        _library.squares.restype = ctypes.c_int64
    except (OSError, AttributeError):
        _library = None


def sum_squares(n):
    # i64 holds the sum up to this bound; everything else keeps the Python path.
    if _library is not None and type(n) is int and 0 <= n <= 3_000_000:
        return _library.squares(n)
    total = 0
    for i in range(n):
        total += i * i
    return total
""",
}
# Passes the fixture's own small assertions; only the replayed calls expose it.
PYTHON_WRONG = {
    "native/squares.rs": """\
#[unsafe(no_mangle)]
pub extern "C" fn squares(n: i64) -> i64 {
    (0..n).map(|i| i * i).sum::<i64>() + i64::from(n > 100)
}
""",
}
PYTHON_PROBE = [
    "python",
    "-c",
    "import ctypes; real = ctypes.CDLL; hits = []; "
    "ctypes.CDLL = lambda *a, **k: (real(*a, **k), hits.append(1))[0]; "
    "import kernel; assert kernel.sum_squares(20) == 2470; print(int(bool(hits)))",
]

TYPESCRIPT_RUST = """\
use std::collections::HashSet;

// SAFETY (all three exports): this module is the only definition of each symbol.
#[unsafe(no_mangle)]
pub extern "C" fn alloc(len: usize) -> *mut f64 {
    Box::into_raw(vec![0.0_f64; len].into_boxed_slice()) as *mut f64
}

/// # Safety
/// `pointer` must come from `alloc(len)` with this `len`, be released once,
/// and have no live reference into it.
#[unsafe(no_mangle)]
pub unsafe extern "C" fn release(pointer: *mut f64, len: usize) {
    // SAFETY: the caller returns the exact boxed slice that `alloc` leaked.
    drop(unsafe { Box::from_raw(std::ptr::slice_from_raw_parts_mut(pointer, len)) });
}

/// Keeps first occurrences in place (the SameValueZero equality of `includes`).
///
/// # Safety
/// `pointer` must come from `alloc(len)` with this `len`, not yet released,
/// and nothing else may read or write it during the call.
#[unsafe(no_mangle)]
pub unsafe extern "C" fn unique(pointer: *mut f64, len: usize) -> usize {
    // SAFETY: the caller guarantees `len` initialized values with exclusive access.
    let values = unsafe { std::slice::from_raw_parts_mut(pointer, len) };
    let mut seen = HashSet::with_capacity(len);
    let mut kept = 0;
    for index in 0..len {
        let value = values[index];
        let key = if value.is_nan() {
            f64::NAN.to_bits()
        } else if value == 0.0 {
            0
        } else {
            value.to_bits()
        };
        if seen.insert(key) {
            values[kept] = value;
            kept += 1;
        }
    }
    kept
}
"""
TYPESCRIPT_PORT = {
    "native/unique.rs": TYPESCRIPT_RUST,
    "native/build.mjs": """\
// Build the Rust module from the project root.
import { execFileSync } from "node:child_process";

execFileSync(
  "rustc",
  ["--edition=2024", "--target", "wasm32-unknown-unknown", "--crate-type=cdylib", "-O", "native/unique.rs", "-o", "native/unique.wasm"],
  { stdio: "inherit" },
);
""",
    "unique.ts": """\
import { readFileSync } from "node:fs";

type Port = {
  memory: WebAssembly.Memory;
  alloc(len: number): number;
  release(pointer: number, len: number): void;
  unique(pointer: number, len: number): number;
};

let port: Port | undefined;
if (process.env.FAST_ANYTHING_DISABLE !== "1") {
  try {
    const bytes = readFileSync(new URL("./native/unique.wasm", import.meta.url));
    port = new WebAssembly.Instance(new WebAssembly.Module(bytes)).exports as unknown as Port;
  } catch {
    port = undefined;
  }
}

export function unique(values: number[]): number[] {
  if (port !== undefined && Array.isArray(values)) {
    let plain = true;
    for (let i = 0; plain && i < values.length; i++) plain = typeof values[i] === "number";
    if (plain) {
      const length = values.length;
      const pointer = port.alloc(length);
      try {
        new Float64Array(port.memory.buffer, pointer, length).set(values);
        const kept = port.unique(pointer, length);
        return Array.from(new Float64Array(port.memory.buffer, pointer, kept));
      } finally {
        port.release(pointer, length);
      }
    }
  }
  const keys: number[] = [];
  const output: number[] = [];
  for (const value of values) {
    if (keys.includes(value)) continue;
    keys.push(value);
    output.push(value);
  }
  return output;
}
""",
}
TYPESCRIPT_WRONG = {
    "native/unique.rs": TYPESCRIPT_RUST.replace(
        "\n    kept\n}\n", "\n    if len > 1000 { kept - 1 } else { kept }\n}\n"
    ),
}
TYPESCRIPT_PROBE = [
    "node",
    "--input-type=module",
    "-e",
    "let bound = 0; const Real = WebAssembly.Instance; "
    "WebAssembly.Instance = class extends Real { constructor(...a) { super(...a); "
    "if (typeof this.exports.unique === 'function') bound = 1; } }; "
    "const { unique } = await import('./unique.ts'); "
    "if (JSON.stringify(unique([3, 2, 3])) !== '[3,2]') process.exit(2); console.log(bound)",
]


def run(command, cwd, *, code=0, env=None):
    result = subprocess.run(
        [str(part) for part in command],
        cwd=cwd,
        env=env,
        capture_output=True,
        timeout=600,
    )
    if result.returncode != code:
        raise AssertionError(
            f"Unexpected exit {result.returncode} (expected {code}): {command!r}\n"
            + result.stdout.decode("utf-8", errors="replace")[-4000:]
            + result.stderr.decode("utf-8", errors="replace")[-4000:]
        )
    return result.stdout


def files(folder):
    return {
        path.relative_to(folder).as_posix(): path.read_bytes()
        for path in sorted(folder.rglob("*"))
        if path.is_file() and "__pycache__" not in path.parts
    }


def write(folder, sources):
    for name, text in sources.items():
        path = folder / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")


def exercise(cli_js, source, *, workload, focus, app, probe, port, wrong, build, output):
    with tempfile.TemporaryDirectory(prefix="rustforge-fast-") as folder:
        project = Path(folder) / "fixture"
        shutil.copytree(source, project, ignore=shutil.ignore_patterns("__pycache__"))
        sessions = Path(folder) / "sessions"
        env = dict(os.environ, PYTHONUTF8="1", PYTHONDONTWRITEBYTECODE="1", FAST_ANYTHING_HOME=str(sessions))
        env.pop("FAST_ANYTHING_DISABLE", None)
        file, function = focus.split("::")
        original = project / file
        comment = b"\n# changed\n" if file.endswith(".py") else b"\n// changed\n"

        def cli(*args, code=0):
            return json.loads(run(["node", cli_js, *args, "--json", "--compact"], project, code=code, env=env))

        def switched(command, disabled=False):
            call_env = dict(env)
            if disabled:
                call_env["FAST_ANYTHING_DISABLE"] = "1"
            return run(command, project, env=call_env).strip()

        def bound(disabled=False):
            return switched(probe, disabled) == b"1"

        before = files(project)
        baseline = switched(app)
        assert not bound(), "Expected the original function before apply"

        assert cli("inspect")["project"]["workloads"] == [workload]
        assert not sessions.exists(), "inspect must not start a session"
        scan = cli("scan")
        session = scan["session"]
        assert scan["scan"]["level"] == "replay"
        assert all(scan["scan"]["stdoutChecks"].values()), scan["scan"]["stdoutChecks"]
        plan = cli("plan", "--session", session, "--port", "--target", "rust")["plan"]
        assert (plan["focus"]["file"], plan["focus"]["name"]) == (file, function), plan["focus"]
        assert any(c["strategy"] == "port-rust" and c["available"] for c in plan["choices"]), plan["choices"]
        prepared = cli("prepare", "--session", session, "--port", "--target", "rust", "--focus", focus)
        attempt = prepared["attempt"]["id"]
        trial = Path(prepared["workspace"]).resolve()
        assert trial.is_dir() and trial.is_relative_to(sessions.resolve())
        verify = ("verify", "--session", session, "--attempt", attempt)

        refused = cli("apply", "--session", session, code=1)
        assert "winning attempt" in refused["error"]["message"], refused

        # A compiling but incorrect port: the fixture's own tests pass, replay does not.
        write(trial, {**port, **wrong})
        failed = cli(*verify, code=3)["attempt"]["result"]
        assert failed["status"] == "rejected", failed
        assert failed["reason"].startswith(f"replay mismatch on {focus}"), failed
        cli("apply", "--session", session, code=1)
        assert files(project) == before

        write(trial, port)
        result = cli(*verify)["attempt"]["result"]
        assert result["status"] == "keep" and result["level"] == "replay", result
        replay = result["replay"]
        assert replay["recorded"] > 0 and replay["heldOut"] > 0 and replay["caught"] > 0, replay
        assert result["timing"]["speedup"] > 1 and result["timing"]["runs"] >= 3, result["timing"]
        assert files(project) == before, "Verification changed the project"

        # A project change after the scan must block apply.
        original.write_bytes(before[file] + comment)
        try:
            refused = cli("apply", "--session", session, code=1)
            assert "changed since scan" in refused["error"]["message"], refused
            assert original.read_bytes() == before[file] + comment
        finally:
            original.write_bytes(before[file])

        assert "native/" in cli("diff", "--session", session)["diff"]
        cli("apply", "--session", session)
        try:
            # Build outputs of a hand-written port are not installed: the fallback serves first.
            assert not bound()
            assert switched(app) == baseline
            run(build, project, env=env)
            assert bound(), "Applied port silently fell back to the original"
            assert not bound(disabled=True), "Per-run switch did not restore the original"
            assert switched(app) == baseline
            assert switched(app, disabled=True) == baseline
            report = Path(cli("report", "--session", session)["report"])
            assert report.is_file() and (report.parent / "PROOF.md").is_file()

            # A later edit must block undo.
            applied = original.read_bytes()
            original.write_bytes(applied + comment)
            try:
                refused = cli("undo", "--session", session, code=1)
                assert "Refusing to overwrite" in refused["error"]["message"], refused
            finally:
                original.write_bytes(applied)
        finally:
            cli("undo", "--session", session)

        # Undo restores applied sources; build outputs are left for the caller to remove.
        leftover = set(files(project)) - set(before)
        assert output in leftover and all(name.startswith("native/") for name in leftover), leftover
        shutil.rmtree(project / "native")
        assert files(project) == before
        assert not bound(), "Undo did not restore the original function"
        assert switched(app) == baseline
        print(f"{source.name}: replay, apply and rollback fixture, speedup={result['timing']['speedup']:.1f}x")


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n", 1)[0])
    parser.add_argument("upstream", type=Path, help="path to the built, pinned upstream checkout")
    upstream = parser.parse_args().upstream.resolve()
    cli_js = upstream / "dist" / "cli.js"
    worker = upstream / "bin" / ("fa-worker.exe" if os.name == "nt" else "fa-worker")
    if not cli_js.is_file() or not worker.is_file():
        parser.error(f"Build the pinned checkout at {upstream} with `npm run build` first")
    library = "native/squares.dll" if os.name == "nt" else "native/squares.so"
    exercise(
        cli_js,
        upstream / "examples" / "kernel",
        workload="squares",
        focus="kernel.py::sum_squares",
        app=["python", "main.py"],
        probe=PYTHON_PROBE,
        port=PYTHON_PORT,
        wrong=PYTHON_WRONG,
        build=["python", "native/build.py"],
        output=library,
    )
    exercise(
        cli_js,
        upstream / "examples" / "typescript",
        workload="catalog",
        focus="unique.ts::unique",
        app=["node", "main.ts"],
        probe=TYPESCRIPT_PROBE,
        port=TYPESCRIPT_PORT,
        wrong=TYPESCRIPT_WRONG,
        build=["node", "native/build.mjs"],
        output="native/unique.wasm",
    )


if __name__ == "__main__":
    main()
