"""Compare fixed, local CPython dispatch cases. See research/dispatch/README.md."""

from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from typing import NamedTuple


FLAGS = ("-E", "-S", "-B")
TIMEOUT = 10
CODE = """\
args = __import__("sys").argv[:]
import sys
import json
f = sys.flags
spec = __spec__
source = None if spec is None else [spec.name, spec.origin, type(spec.loader).__name__]
print(json.dumps([args, __name__, source, sys.implementation.name, list(sys.version_info),
                  f.ignore_environment, f.no_site, f.dont_write_bytecode, f.isolated]),
      flush=True)
"""
PLAIN = "probe_entry.py"
INIT = "probe_pkg/__init__.py"
MAIN = "probe_pkg/__main__.py"
WORKER = "probe_pkg/worker.py"
SELECT = ("-m", "probe_pkg.worker")


class Case(NamedTuple):
    name: str
    args: tuple[str, ...]
    trace: tuple[str, ...]
    status: int = 0
    stdin: bytes = b""


CASES = (
    Case("command", ("-c", CODE), ("command",)),
    Case("module", ("-m", "probe_entry"), ("module",)),
    Case("command-tail", ("-c", CODE, "-I"), ("command-tail",)),
    Case("module-tail", ("-m", "probe_entry", "-I"), ("module-tail",)),
    Case("file", (PLAIN,), ("file",)),
    Case("pipe", (), ("pipe",), stdin=CODE.encode()),
    Case("dash", ("-",), ("dash",), stdin=CODE.encode()),
    Case("package", ("-m", "probe_pkg"), ("lookup", "package")),
    Case("worker", SELECT, ("lookup", "worker")),
    Case("missing", SELECT, ("lookup",), 1),
    Case("stopped", SELECT, ("lookup", "worker"), 7),
)


def fixtures(case):
    files = {PLAIN: CODE, INIT: CODE, MAIN: CODE}
    if case.name != "missing":
        files[WORKER] = CODE + ("raise SystemExit(7)\n" if case.name == "stopped" else "")
    return files


def markers(root):
    """Recognize only whole records. Never copy arbitrary program output into the report."""
    def record(args, module=None, file=None, name="__main__"):
        spec = [module, str(root / file), "SourceFileLoader"] if module else None
        return json.dumps([args, name, spec, "cpython", list(sys.version_info),
                           1, 1, 1, 0]).encode("ascii")

    plain = str(root / PLAIN)
    return {
        record(["-c"]): "command",
        record([plain], "probe_entry", PLAIN): "module",
        record(["-c", "-I"]): "command-tail",
        record([plain, "-I"], "probe_entry", PLAIN): "module-tail",
        record([PLAIN]): "file",
        record([""]): "pipe",
        record(["-"]): "dash",
        record(["-m"], "probe_pkg", INIT, name="probe_pkg"): "lookup",
        record([str(root / MAIN)], "probe_pkg.__main__", MAIN): "package",
        record([str(root / WORKER)], "probe_pkg.worker", WORKER): "worker",
    }


def classify(case, root, result):
    table = markers(root)
    trace = tuple(table.get(line, "unknown") for line in result.stdout.splitlines())
    diagnostic = "other" if result.stderr else "none"
    lines = result.stderr.splitlines()
    if len(lines) == 1 and lines[0].endswith(b": No module named probe_pkg.worker"):
        diagnostic = "missing-worker"
    expected = "missing-worker" if case.name == "missing" else "none"
    match = (trace == case.trace and result.returncode == case.status
             and diagnostic == expected)
    return {"trace": trace, "exit": result.returncode, "diagnostic": diagnostic,
            "outcome": "matched" if match else "divergent"}


def launch(case):
    try:
        with TemporaryDirectory(prefix="dispatch ", dir=Path.cwd()) as folder:
            root = Path(folder)
            (root / "probe_pkg").mkdir()
            for name, code in fixtures(case).items():
                (root / name).write_bytes(code.encode("ascii"))
            result = subprocess.run(
                [sys.executable, *FLAGS, *case.args], input=case.stdin, env={},
                cwd=root, capture_output=True, timeout=TIMEOUT, check=False,
            )
            return classify(case, root, result)
    except subprocess.TimeoutExpired:
        return {"outcome": "timeout"}
    except OSError:
        return {"outcome": "unavailable"}


def experiment():
    rows = []
    for order, cases in (("forward", CASES), ("reverse", reversed(CASES))):
        for case in cases:
            rows.append({"order": order, "case": case.name, **launch(case)})
    return {
        "method": "dispatch-1",
        "tool_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
        "implementation": sys.implementation.name,
        "version": list(sys.version_info),
        "flags": FLAGS,
        "timeout_seconds": TIMEOUT,
        "matched": sum(row["outcome"] == "matched" for row in rows),
        "total": len(rows),
        "rows": rows,
    }


if __name__ == "__main__":
    if len(sys.argv) != 1 or sys.implementation.name != "cpython":
        sys.exit("Run with CPython and no additional arguments.")
    report = experiment()
    print(json.dumps(report, sort_keys=True, indent=2))
    sys.exit(0 if report["matched"] == report["total"] else 1)
