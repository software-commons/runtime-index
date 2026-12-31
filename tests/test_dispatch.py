"""Synthetic traces only. No interpreter launches are needed for these checks."""

from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch


spec = spec_from_file_location("dispatch", Path(__file__).resolve().parents[1]
                               / "tools" / "probe_dispatch.py")
probe = module_from_spec(spec)
spec.loader.exec_module(probe)
CASES = {case.name: case for case in probe.CASES}
ROOT = Path.cwd() / "private directory"
MISSING = b"private interpreter: No module named probe_pkg.worker\r\n"


def event(args, module=None, file=None, name="__main__"):
    source = [module, str(ROOT / file), "SourceFileLoader"] if module else None
    fields = [args, name, source, "cpython", list(sys.version_info), 1, 1, 1, 0]
    return json.dumps(fields).encode("ascii") + b"\r\n"


LOOKUP = event(["-m"], "probe_pkg", "probe_pkg/__init__.py", "probe_pkg")
WORKER = event([str(ROOT / "probe_pkg/worker.py")], "probe_pkg.worker", "probe_pkg/worker.py")


def assess(case, data, code=0, err=b""):
    result = subprocess.CompletedProcess([], code, data, err)
    row = probe.classify(CASES[case], ROOT, result)
    if "private" in json.dumps(row):
        raise AssertionError("private path or diagnostic leaked")
    return row["outcome"]


class DispatchTests(unittest.TestCase):
    def test_positive_and_wrong_modes(self):
        path = str(ROOT / "probe_entry.py")
        examples = {
            "command": event(["-c"]),
            "module": event([path], "probe_entry", "probe_entry.py"),
            "command-tail": event(["-c", "-I"]),
            "module-tail": event([path, "-I"], "probe_entry", "probe_entry.py"),
            "pipe": event([""]),
            "dash": event(["-"]),
            "file": event(["probe_entry.py"]),
            "package": LOOKUP + event([str(ROOT / "probe_pkg/__main__.py")],
                                      "probe_pkg.__main__", "probe_pkg/__main__.py"),
            "worker": LOOKUP + WORKER,
        }
        for case in examples:
            for observed, data in examples.items():
                with self.subTest(case=case, observed=observed):
                    expected = "matched" if case == observed else "divergent"
                    self.assertEqual(assess(case, data), expected)

    def test_missing_requires_witness_and_specific_diagnostic(self):
        self.assertEqual(assess("missing", LOOKUP, 1, MISSING), "matched")
        for output, code, err in (
            (b"", 1, MISSING), (LOOKUP, 0, MISSING), (LOOKUP, 1, b""),
            (LOOKUP, 1, b"unrelated error\n"), (LOOKUP, 1, MISSING + MISSING),
            (LOOKUP, 1, MISSING.replace(b"worker", b"other")),
            (LOOKUP + WORKER, 1, MISSING),
        ):
            self.assertEqual(assess("missing", output, code, err), "divergent")

    def test_exit_after_entry_and_phase_order(self):
        self.assertEqual(assess("stopped", LOOKUP + WORKER, 7), "matched")
        for trace in (LOOKUP, WORKER, WORKER + LOOKUP, LOOKUP + LOOKUP + WORKER,
                      LOOKUP + WORKER + b"private data\n"):
            self.assertEqual(assess("stopped", trace, 7), "divergent")
        self.assertEqual(assess("worker", LOOKUP + WORKER, 7), "divergent")
        self.assertEqual(assess("stopped", LOOKUP + WORKER), "divergent")

    def test_scope_and_identity_drift(self):
        path = str(ROOT / "probe_entry.py")
        original = event([path], "probe_entry", "probe_entry.py")
        for index, value in ((0, ["-m"]), (0, ["probe_entry.py"]), (0, [path, "-I"]),
                             (1, "probe_entry"), (2, None), (3, "other"),
                             (4, []), (5, 0), (6, 0), (7, 0), (8, 1)):
            record = json.loads(original)
            record[index] = value
            self.assertEqual(assess("module", json.dumps(record).encode()), "divergent")
        for index, value in enumerate(("wrong_module", "another.py", "OtherLoader")):
            record = json.loads(original)
            record[2][index] = value
            self.assertEqual(assess("module", json.dumps(record).encode()), "divergent")

    def test_one_changed_file(self):
        base = probe.fixtures(CASES["missing"])
        for name, suffix in (("worker", ""), ("stopped", "raise SystemExit(7)\n")):
            self.assertEqual(CASES[name].args, ("-m", "probe_pkg.worker"))
            files = probe.fixtures(CASES[name])
            self.assertEqual(files.pop("probe_pkg/worker.py"), probe.CODE + suffix)
            self.assertEqual(files, base)
        self.assertEqual(CASES["missing"].args, CASES["worker"].args)
        self.assertEqual(set(base), {"probe_entry.py", "probe_pkg/__init__.py",
                                     "probe_pkg/__main__.py"})

    def test_launch_limits_and_cleanup(self):
        def fail(args, **options):
            self.assertEqual(args, [sys.executable, "-E", "-S", "-B", "-m", "probe_pkg.worker"])
            self.assertEqual(options["env"], {})
            self.assertEqual(options["timeout"], 10)
            self.assertFalse(options.get("shell", False))
            self.assertFalse((options["cwd"] / "probe_pkg/worker.py").exists())
            raise subprocess.TimeoutExpired(args, 10)

        with patch.object(subprocess, "run", side_effect=fail) as run:
            self.assertEqual(probe.launch(CASES["missing"]), {"outcome": "timeout"})
            self.assertFalse(run.call_args.kwargs["cwd"].exists())
        with patch.object(subprocess, "run", side_effect=OSError("private failure")):
            self.assertEqual(probe.launch(CASES["missing"]), {"outcome": "unavailable"})

    def test_denominator_includes_failed_launch(self):
        rows = [{"outcome": "matched"}] * 21 + [{"outcome": "unavailable"}]
        with patch.object(probe, "launch", side_effect=rows):
            result = probe.experiment()
        self.assertEqual((result["matched"], result["total"]), (21, 22))
        self.assertEqual([row["case"] for row in result["rows"]],
                         list(CASES) + list(reversed(CASES)))


if __name__ == "__main__":
    unittest.main()
