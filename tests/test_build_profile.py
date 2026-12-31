"""Synthetic examples for the three proposed Runtime Index profile rules."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import unittest

from commons_engine import DataError, Engine, VERSION, encode, parse

ROOT = Path(__file__).resolve().parents[1]
STUDY = ROOT / "research/build-profile"
DOCUMENT = parse((STUDY / "knowledge.json").read_bytes())
CASES = parse((STUDY / "cases.json").read_bytes())
HOST = "support-window"
LAUNCH = "execute"
BUNDLE = "bundled-library"
GOOD = {case["operation"]: case["inputs"] for case in CASES if case["case"] == "positive"}


class ProfileTests(unittest.TestCase):
    def setUp(self):
        self.reader = Engine(DOCUMENT)

    def test_proposed_signatures(self):
        plan = parse((ROOT / "research/discovery.json").read_bytes())
        operations = self.reader.describe()["operations"]
        self.assertEqual(VERSION, "1.1.1")
        self.assertEqual(set(operations), {HOST, LAUNCH, BUNDLE})
        source = json.dumps([DOCUMENT["records"], DOCUMENT["rules"]["operations"]],
                            sort_keys=True, separators=(",", ":")).encode()
        self.assertEqual(sha256(source).hexdigest(), DOCUMENT["source"])
        for name, rule in operations.items():
            declared = dict(item.split(":") for item in plan["operations"][name]["inputs"])
            types = {"str": "string", "int": "integer"}
            self.assertEqual(rule["inputs"], {k: types[v] for k, v in declared.items()})
            self.assertEqual((rule["kind"], rule["output"]), ("rule", "boolean"))

    def test_declared_cases(self):
        self.assertEqual(len(CASES), 15)
        for case in CASES:
            with self.subTest(case=case):
                result = self.reader.run(case["operation"], **case["inputs"])
                self.assertEqual(result["status"], case["expect"]["status"])
                self.assertIs(result["value"], case["expect"]["value"])
                self.assertTrue(result["trace"][0]["evidence"])
                self.assertEqual(result["unknown"], [{"id": "c", "field": "host"}]
                                 if case["case"] == "conflict" else [])

    def test_calendar_and_build_pairs(self):
        for name, request in GOOD.items():
            for key, days in (("a", range(10, 20)), ("b", range(12, 18))):
                inputs = request | {"id": key}
                if key == "b" and name != HOST:
                    inputs.update(build="build-b")
                    if name == BUNDLE:
                        inputs.update(library="core", revision="r2")
                for day in range(7, 27):
                    with self.subTest(name=name, key=key, day=day):
                        result = self.reader.run(name, **dict(inputs, day=day))
                        expected = day in (days if name == BUNDLE else range(10, 20))
                        self.assertEqual(result["status"], "unqualified")
                        self.assertIs(result["value"], expected)

    def test_single_substitutions(self):
        for name, request in GOOD.items():
            for key in set(request) - {"day", "id"}:
                with self.subTest(name=name, key=key):
                    other = {"build": "build-b", "library": "core", "revision": "r2"}.get(key, "other")
                    result = self.reader.run(name, **(request | {key: other}))
                    self.assertIs(result["value"], False)
                    self.assertEqual(result["status"], "unqualified")
            if name != HOST:
                self.assertIs(self.reader.run(name, **dict(request, id="b"))["value"], False)

    def test_typed_inputs_and_identity_resolution(self):
        for name, request in GOOD.items():
            for key in request:
                missing = dict(request)
                del missing[key]
                with self.subTest(name=name, key=key):
                    with self.assertRaises(DataError):
                        self.reader.run(name, **missing)
                    with self.assertRaises(DataError):
                        self.reader.run(name, **(request | {key: True}))
            with self.assertRaises(DataError):
                self.reader.run(name, extra=True, **request)
            for invalid in ("missing", "SHARED"):
                with self.assertRaises(DataError):
                    self.reader.run(name, **dict(request, id=invalid))
            self.assertIs(self.reader.run(name, **dict(request, id="PROFILE A"))["value"], True)

    def test_evidence_scope(self):
        dependencies = {
            "target": {HOST, LAUNCH, BUNDLE}, "host": {HOST, LAUNCH, BUNDLE},
            "window": {HOST, LAUNCH, BUNDLE}, "launch": {LAUNCH}, "component": {BUNDLE},
        }
        for premise, affected in dependencies.items():
            for state in ("withdrawn", "insufficient", "unknown", "conflicting"):
                changed = deepcopy(DOCUMENT)
                changed["evidence"][premise]["status"] = state
                reader = Engine(changed)
                for name, request in GOOD.items():
                    with self.subTest(premise=premise, state=state, rule=name):
                        result = reader.run(name, **request)
                        expected = "conflicting" if state == "conflicting" else "unresolved"
                        self.assertEqual(result["status"], expected if name in affected else "unqualified")
                        self.assertIs(result["value"], None if name in affected else True)
                        self.assertEqual(bool(result["unknown"]), name in affected)
                        self.assertEqual(premise in result["trace"][0]["evidence"], name in affected)

    def test_gap_survives_known_mismatch(self):
        changed = deepcopy(DOCUMENT)
        facts = changed["records"][0]["facts"]
        facts["build"]["value"] = facts["profile"]["value"] = None
        reader = Engine(changed)
        for name in (LAUNCH, BUNDLE):
            for host, expected in (("abi-1", None), ("different", False)):
                result = reader.run(name, **dict(GOOD[name], host=host))
                self.assertEqual(result["status"], "unresolved")
                self.assertIs(result["value"], expected)
                self.assertEqual(result["unknown"], [{"id": "a", "field": field}
                                                     for field in ("build", "profile")])

    def test_order(self):
        changed = deepcopy(DOCUMENT)
        changed["records"].reverse()
        reader = Engine(changed)
        for case in CASES:
            name, inputs = case["operation"], case["inputs"]
            original = self.reader.run(name, **inputs)
            self.assertEqual(encode(original), encode(self.reader.run(name, **dict(reversed(inputs.items())))))
            other = reader.run(name, **inputs)
            for key in ("status", "value", "unknown", "explanation"):
                self.assertEqual(other[key], original[key])
            self.assertEqual(other["trace"][0]["evidence"], original["trace"][0]["evidence"])


if __name__ == "__main__":
    unittest.main()
