"""Offline tests. No other index checkouts required."""
from datetime import date
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from commons_engine import DataError

from examples import target


class Target(unittest.TestCase):
    def test_boundaries_and_calendar(self):
        for d in range(9, 22):
            with self.subTest(d=d):
                report = target.inspect(date(1970, 1, d + 1), "b")
                self.assertEqual(report["utc_days"], d)
                self.assertEqual(report["calendar"], 19700101 + d)
                checks = report["checks"]
                for label in ("window", "launch", "library"):
                    result = checks[label]["answer"]
                    self.assertEqual(result["status"], "unqualified")
                    expected = 12 <= d < 18 if label == "library" else 10 <= d < 20
                    self.assertIs(result["value"], expected)
                self.assertEqual(checks["availability"]["holds"], ["missing", "outside raw calendar"])
                self.assertIsNone(checks["manifest"]["answer"])
                self.assertIn("language", report["gaps"])
                self.assertEqual(report["execution_target"], "withheld")

    def test_conflict_survives_absent_and_withdrawn_peers(self):
        report = target.inspect(date(1970, 1, 15), "c", withdrawn=["software"],
                                stale=["software", "platform"])
        for check in ("window", "launch", "library"):
            result = report["checks"][check]["answer"]
            self.assertEqual(result["status"], "conflicting")
            self.assertIsNone(result["value"])
        self.assertEqual(report["checks"]["literal"]["holds"], ["missing", "stale", "withdrawn"])
        self.assertEqual(report["documents"]["platform"]["holds"], ["missing", "stale"])

    def test_input_integrity(self):
        with tempfile.TemporaryDirectory() as parent:
            root = Path(parent)
            for name, (rel, _) in target.FILES.items():
                path = root / rel
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(b'{"edition":"0.1.1"}')
                info, reader = target.load(name, root, (), ())
                self.assertTrue(info["holds"])
                self.assertIsNone(reader)
            notice = root / target.ADVISORY
            notice.parent.mkdir(parents=True)
            notice.write_bytes(b"{}")
            info, reader = target.load("platform", root, (), ())
            self.assertEqual(info["holds"], ["selection advisory"])
            self.assertIsNone(reader)

    def test_unsupported_reader_or_request(self):
        with patch.object(target, "VERSION", "1.2.0"), self.assertRaises(DataError):
            target.inspect(date(1970, 1, 15), "a")
        for day, profile in [("20261014", "a"), (19700101, "a"), (date(1970, 1, 15), "d")]:
            with self.assertRaises(DataError):
                target.inspect(day, profile)
        with self.assertRaises(DataError):
            target.inspect(date(2026, 10, 13), "b", withdrawn=["unknown"])

    def test_day_bounds_use_the_supplied_date(self):
        for year, outside in ((1999, True), (2000, False), (2100, False), (2101, True)):
            report = target.inspect(date(year, 1, 1), "a")
            holds = report["checks"]["availability"]["holds"]
            self.assertEqual("outside raw calendar" in holds, outside)
