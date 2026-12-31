"""Check one local copy against the paired provisional M1 citation records offline."""

import argparse
from hashlib import sha256
import json
from pathlib import Path, PureWindowsPath
import sys


ROOT = Path(__file__).resolve().parents[1]
REVIEW = "research/runtime-m1/review"
# This immutable comparison binds the full set of author records, including
# both dependencies when the same text was cited for two claims.
COMPARISON_SHA256 = "a73060332e3d0bc245a23fbb08ac066f33f18ebeda0bbdb9973c8f11396f2146"
MAX_BYTES = 128 * 1024  # All M1 ranged inputs and individual records fit.


def read_local(path):
    if PureWindowsPath(path).drive.startswith("\\\\") or str(path).startswith("//"):
        raise ValueError("expected a local path")
    if path.is_symlink() or not path.is_file():
        raise ValueError("missing or non-regular file")
    with path.open("rb") as stream:
        data = stream.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError("file exceeds M1 size limit")
    return data


def record(name, digest):
    path = ROOT / name
    if not path.resolve().is_relative_to(ROOT):
        raise ValueError("record outside repository")
    data = read_local(path)
    if sha256(data).hexdigest() != digest:
        raise ValueError("metadata SHA-256 mismatch")
    return json.loads(data)


def citations(source_id):
    comparison = record(f"{REVIEW}/comparison.json", COMPARISON_SHA256)
    files = comparison["author_files"]
    ranges_path = "research/m1/ranges.json"
    ranges = record(ranges_path, files[ranges_path])["files"]
    # Require exact membership before using any user input in a record path.
    key = source_id.removeprefix("m1-")
    if not source_id.startswith("m1-") or key not in ranges:
        raise ValueError("unknown or unranged M1 source ID")
    spans = ranges[key]
    source_path = f"sces/records/source/{source_id}--1.json"
    source = record(source_path, files[source_path])
    basis = {"kind": "source", "id": source_id, "revision": 1}
    if any(source[k] != v for k, v in basis.items()):
        raise ValueError("source identity mismatch")

    locator = ", ".join(f"L{a}-L{b}" for a, b in (s["lines"] for s in spans))
    count = 0
    for name, digest in files.items():
        if not name.startswith("sces/records/dependency/"):
            continue
        dependency = record(name, digest)
        if dependency["basis"] == basis:
            if dependency["citation"]["locator"] != locator:
                raise ValueError("citation locator mismatch")
            count += 1
    if not count or not spans:
        raise ValueError("missing citation coverage")
    return source["captured_sha256"], spans, count


def check_bytes(data, digest, spans):
    if sha256(data).hexdigest() != digest:
        raise ValueError("whole-file SHA-256 mismatch")
    # Keep LF, CRLF and an unterminated final line in their original bytes.
    offsets = [0]
    for line in data.splitlines(keepends=True):
        offsets.append(offsets[-1] + len(line))
    for span in spans:
        first, last = span["lines"]
        start, end = span["start"], span["end"]
        if not 1 <= first <= last < len(offsets):
            raise ValueError("line range out of bounds")
        if (start, end) != (offsets[first - 1], offsets[last]):
            raise ValueError(f"byte offsets disagree with L{first}-L{last}")
        if sha256(data[start:end]).hexdigest() != span["sha256"]:
            raise ValueError(f"citation SHA-256 mismatch at L{first}-L{last}")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source_id", help="exact ranged source ID, e.g. m1-py12-cmdline")
    parser.add_argument("copy", type=Path, help="local file with original line endings")
    args = parser.parse_args(argv)
    try:
        digest, spans, count = citations(args.source_id)
        check_bytes(read_local(args.copy), digest, spans)
    except (OSError, ValueError, RuntimeError) as error:
        reason = str(error) if isinstance(error, ValueError) else "unreadable local file"
        print(f"Check failed: {reason}", file=sys.stderr)
        return 1
    print(f"{args.source_id} SHA-256 {digest} matched {len(spans)} ranges "
          f"and {count} dependency records (provisional, byte check only)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
