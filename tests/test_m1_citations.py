"""Offline tests using the paired M1 metadata and synthetic source bytes."""

from contextlib import redirect_stderr, redirect_stdout
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
spec = spec_from_file_location("check_m1_citations", ROOT / "tools/check_m1_citations.py")
check = module_from_spec(spec)
spec.loader.exec_module(check)


class CitationTests(unittest.TestCase):
    def test_paired_inventory(self):
        files = json.loads((ROOT / "research/m1/ranges.json").read_bytes())["files"]
        self.assertEqual(len(files), 21)
        spans = dependencies = 0
        for key, expected in files.items():
            with self.subTest(key=key):
                digest, ranges, count = check.citations(f"m1-{key}")
                self.assertRegex(digest, r"^[0-9a-f]{64}$")
                self.assertEqual(ranges, expected)
                self.assertGreater(count, 0)
                spans += len(ranges)
                dependencies += count
        self.assertEqual((spans, dependencies), (51, 35))

    def test_unknown_unranged_and_traversal(self):
        for source in ("m1-py12-tag", "m1-py13-tag", "py12-main", "m1-py13-none",
                       "m1-../py12-cmdline", "m1-py12-main/../../other"):
            with self.subTest(source=source), self.assertRaisesRegex(ValueError, "unranged"):
                check.citations(source)

    def test_tampered_or_missing_metadata(self):
        read = check.read_local
        for target in ("comparison.json", "ranges.json", "m1-py12-main--1.json",
                       "m1-712619c026db4415a42f435f652ca52e-main--1.json"):
            def altered(path):
                return b"{}" if path.name == target else read(path)

            with self.subTest(target=target), patch.object(check, "read_local", altered):
                with self.assertRaisesRegex(ValueError, "metadata SHA-256"):
                    check.citations("m1-py12-main")

        def missing(path):
            if path.name == "m1-712619c026db4415a42f435f652ca52e-main--1.json":
                raise FileNotFoundError
            return read(path)

        with patch.object(check, "read_local", missing), self.assertRaises(FileNotFoundError):
            check.citations("m1-py12-main")

    def test_mislabeled_dependency_locator(self):
        record = check.record

        def mislabeled(name, digest):
            result = record(name, digest)
            if name.endswith("m1-7b0c52e743974952885bb63fd5b1eaaf-main--1.json"):
                result["citation"]["locator"] = "L53-L98"  # Omits second span.
            return result

        with patch.object(check, "record", mislabeled), self.assertRaisesRegex(ValueError, "locator"):
            check.citations("m1-py12-main")

    def test_byte_offsets_line_endings_and_final_line(self):
        data = b"skip\n\xc3\xa9\r\nnext\nlast"
        digest = sha256(data).hexdigest()
        first = dict(lines=[2, 3], start=5, end=14, sha256=sha256(data[5:14]).hexdigest())
        last = dict(lines=[4, 4], start=14, end=18, sha256=sha256(b"last").hexdigest())
        check.check_bytes(data, digest, [first, last])
        for changed in (data.replace(b"skip", b"omit"), data.replace(b"\r\n", b"\n")):
            with self.assertRaisesRegex(ValueError, "whole-file"):
                check.check_bytes(changed, digest, [first, last])
        for change in (dict(lines=[0, 4]), dict(lines=[3, 3]), dict(lines=[4, 5]),
                       dict(start=13), dict(end=17), dict(sha256="0" * 64)):
            with self.subTest(change=change), self.assertRaises(ValueError):
                check.check_bytes(data, digest, [first, last | change])

    def test_cli_uses_bounded_raw_copy_and_omits_paths(self):
        data = b"raise SystemExit(99)\r\n"
        digest = sha256(data).hexdigest()
        span = dict(lines=[1, 1], start=0, end=len(data), sha256=digest)
        with TemporaryDirectory() as tmp, patch.object(check, "citations", return_value=(digest, [span], 1)):
            path = Path(tmp) / "private.py"
            for content, expected in ((None, 1), (data, 0), (data + b"!", 1),
                                      (b"a" * (check.MAX_BYTES + 1), 1)):
                if content is not None:
                    path.write_bytes(content)
                out, err = StringIO(), StringIO()
                with redirect_stdout(out), redirect_stderr(err):
                    self.assertEqual(check.main(["m1-example", str(path)]), expected)
                self.assertNotIn(str(path), out.getvalue() + err.getvalue())
                self.assertEqual(bool(err.getvalue()), bool(expected))
                self.assertEqual(bool(out.getvalue()), not expected)


if __name__ == "__main__":
    unittest.main()
