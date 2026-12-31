"""Optional checks against the two exact inputs in examples/target.md."""
import argparse
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from commons_engine import Engine, encode, parse

ROOT = Path(__file__).resolve().parents[1]


def cli(day, *args):
    flags = ["-I"] if sys.flags.isolated else []
    run = subprocess.run([sys.executable, "-B", *flags, ROOT / "examples/target.py",
                          day, *args, "--json"], capture_output=True, check=True, timeout=60)
    return parse(run.stdout)


class Replay(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.peers = ("--software", software, "--platform", platform)
        cls.readers = {
            "platform": Engine.open(platform / "knowledge"),
            "software": Engine.open(software / "fixtures/resolve-bundled-runtime"),
            "runtime": Engine.open(ROOT / "research/build-profile"),
        }
        cls.baseline = cli("2026-10-13", *cls.peers)

    def compare(self, report, expected, *, conflicts=()):
        self.assertEqual(report["execution_target"], "withheld")
        self.assertEqual(set(report["gaps"]), {"language", "platform", "software", "authority"})
        self.assertEqual(set(expected), set(report["checks"]))
        for label, check in report["checks"].items():
            actual, owner = check["answer"], check["owner"]
            if expected[label] == "held":
                self.assertTrue(check["holds"])
                self.assertIsNone(actual)
                continue
            self.assertEqual(check["holds"], [])
            self.assertEqual(self.readers[owner].identity, report["documents"][owner]["identity"])
            direct = self.readers[owner].run(check["operation"], **check["inputs"])
            self.assertEqual(encode(actual), encode(direct))
            status = "conflicting" if label in conflicts else "unqualified"
            self.assertEqual(actual["status"], status)
            self.assertIs(actual["value"], expected[label])

    def test_date_pair(self):
        for report, day, supported in ((self.baseline, 13, True),
                                      (cli("2026-10-14", *self.peers), 14, False)):
            self.assertEqual(report["utc_days"], 20726 + day)
            self.assertEqual(report["calendar"], 20261000 + day)
            self.compare(report, dict(window=False, launch=False, library=False,
                                      manifest=True, literal=False, availability=supported))

    def test_separate_manifest_and_build(self):
        report = cli("1970-01-15", *self.peers)
        self.compare(report, dict(window=True, launch=True, library=True,
                                  manifest=True, literal=False, availability="held"))
        checks = report["checks"]
        self.assertEqual(checks["manifest"]["inputs"]["build"], "r17")
        self.assertEqual(checks["literal"]["inputs"]["build"], checks["launch"]["inputs"]["build"])
        self.assertEqual(checks["availability"]["holds"], ["outside raw calendar"])

    def test_disputed_and_wrong_build(self):
        report = cli("1970-01-15", "--software", software, "--profile", "c", "--disputed")
        self.compare(report, dict(window=None, launch=None, library=None,
                                  manifest=None, literal=False, availability="held"),
                     conflicts={"window", "launch", "library", "manifest", "literal"})
        self.assertEqual(report["checks"]["literal"]["answer"]["unknown"],
                         [{"field": "componentRelease", "id": "conflict"}])

    def test_held_input_preserves_siblings(self):
        for label, option in (("runtime", "--withdrawn"), ("platform", "--stale"),
                              ("software", "--withdrawn")):
            report = cli("2026-10-13", *self.peers, option, label)
            self.assertEqual(report["documents"][label]["holds"], [option[2:]])
            self.assertEqual(report["execution_target"], "withheld")
            for name, call in report["checks"].items():
                if call["owner"] == label:
                    self.assertIsNone(call["answer"])
                else:
                    self.assertEqual(call, self.baseline["checks"][name])

    def test_same_name_changed_edition(self):
        with tempfile.TemporaryDirectory() as tmp:
            rel = "fixtures/resolve-bundled-runtime/knowledge.json"
            changed = parse((software / rel).read_bytes())
            changed["edition"] = "0.1.1"
            path = Path(tmp) / rel
            path.parent.mkdir(parents=True)
            path.write_bytes(encode(changed))
            report = cli("1970-01-15", "--software", tmp)
            self.assertEqual(report["documents"]["software"]["holds"], ["input digest mismatch"])
            self.compare(report, dict(window=True, launch=True, library=True,
                                      manifest="held", literal="held", availability="held"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("software", type=Path)
    parser.add_argument("platform", type=Path)
    args = parser.parse_args()
    software, platform = args.software.resolve(), args.platform.resolve()
    unittest.main(argv=[sys.argv[0]], verbosity=2)
