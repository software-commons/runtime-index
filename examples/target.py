"""Inspect a proposed execution target with independently pinned offline inputs."""
import argparse
from datetime import date
from pathlib import Path
import sys

from commons_engine import DataError, Engine, VERSION, digest, encode, parse

ROOT = Path(__file__).resolve().parents[1]
FILES = {
    "runtime": ("research/build-profile/knowledge.json",
                "def7b76ff5944b3f4bdd96c2a9a4ebcbedda4002a9d94241c7c5d50b3dd89623"),
    "software": ("fixtures/resolve-bundled-runtime/knowledge.json",
                 "d9ef7f6ebf988445a47b7070a680c30b9da10dde9e95db206fb359001309b013"),
    "platform": ("knowledge/knowledge.json",
                 "baaae293787adb18bc23ef28e65b7c69790e28d959d72d873719c0489f090ab1"),
}
MANIFEST = "f75071ca1133ed522f048c44ca4a45e3f421fe8cfd79c622110fc4bc6a461722"
ADVISORY = "sces/advisories/pi-v1-rc2.json"


def checked(root, name, pin):
    path = (root / name).resolve()
    if not path.is_relative_to(root) or not path.is_file():
        raise DataError("missing or external file")
    with path.open("rb") as f:
        raw = f.read(1_048_577)
    if len(raw) > 1_048_576 or digest(raw) != pin:
        raise DataError("input digest mismatch")
    return raw


def platform_input(root, name, pin):
    # Preserve the candidate's full input check, including its selection.
    try:
        (root / ADVISORY).lstat()
    except FileNotFoundError:
        pass
    else:
        raise DataError("selection advisory")
    manifest = parse(checked(root, "knowledge/inputs.json", MANIFEST))
    if manifest.get(name) != pin:
        raise DataError("wrong platform document")
    for path, expected in manifest.items():
        if path != name:
            checked(root, path, expected)
    return checked(root, name, pin)


def load(owner, root, stale, withdrawn):
    name, pin = FILES[owner]
    holds = []
    if root is None:
        holds.append("missing")
    if owner in stale:
        holds.append("stale")
    if owner in withdrawn:
        holds.append("withdrawn")
    info = {"file": name, "raw_sha256": pin, "holds": holds}
    if holds:
        return info, None
    try:
        read = platform_input if owner == "platform" else checked
        raw = read(root.resolve(), name, pin)
        reader = Engine(parse(raw))
    except DataError as error:
        holds.append(str(error))
    except (OSError, RuntimeError):
        holds.append("unreadable")
    else:
        info["identity"] = reader.identity
        return info, reader
    return info, None


def inspect(day, profile, *, platform=None, software=None, disputed=False, stale=(), withdrawn=()):
    if VERSION != "1.1.1":
        raise DataError("expected Commons Engine 1.1.1")
    if type(day) is not date or profile not in ("a", "b", "c") or type(disputed) is not bool:
        raise DataError("invalid example")
    if not set(stale).union(withdrawn) <= FILES.keys():
        raise DataError("unknown input")

    documents, readers, calls = {}, {}, {}
    for owner, root in (("runtime", ROOT), ("software", software), ("platform", platform)):
        documents[owner], readers[owner] = load(owner, root, stale, withdrawn)

    def ask(label, owner, operation, inputs, *, limits=()):
        holds = documents[owner]["holds"] + list(limits)
        answer = None if holds else readers[owner].run(operation, **inputs)
        calls[label] = {"owner": owner, "operation": operation, "inputs": inputs,
                        "holds": holds, "answer": answer}

    days = (day - date(1970, 1, 1)).days
    stamp = day.year * 10000 + day.month * 100 + day.day
    base = dict(id=profile, day=days, host="abi-1")
    build = dict(base, build="build-" + profile, profile="base", configuration="clean")
    lib, revision = {"a": ("text", "r1"), "b": ("core", "r2"), "c": ("text", "r3")}[profile]
    ask("window", "runtime", "support-window", base)
    ask("launch", "runtime", "execute",
        dict(build, product="product-1", edition="lang-2", mode="cli", feature="strict"))
    ask("library", "runtime", "bundled-library", dict(build, library=lib, revision=revision))

    # Test both the separate manifest example and literal reuse of the caller's
    # build spelling. Neither request asserts a shared product namespace.
    manifest = dict(id="conflict" if disputed else "premise", suite="tools", release="12",
                    runtime="runner", component="4.2", inManifest=True)
    ask("manifest", "software", "resolve-bundled-runtime", dict(manifest, build="r17"))
    ask("literal", "software", "resolve-bundled-runtime", dict(manifest, build=build["build"]))
    bounds = () if 2000 <= day.year <= 2100 else ("outside raw calendar",)
    ask("availability", "platform", "available", dict(id="p7ec1", day=stamp), limits=bounds)

    # These are fixed gaps in this example, even when individual calls succeed.
    gaps = {
        "language": "No edition or semantics record for lang-2.",
        "platform": "No mapping from abi-1 to the target environment at p7ec1.",
        "software": "No mapping from product-1 and its build to runner 4.2 in tools 12.",
        "authority": "No approved input chain, applicability review or distribution decision.",
    }
    return {"day": day.isoformat(), "utc_days": days, "calendar": stamp,
            "documents": documents, "checks": calls, "gaps": gaps, "execution_target": "withheld"}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("day", type=date.fromisoformat, help="calendar day, e.g. 1970-01-15")
    cli.add_argument("--profile", choices=("a", "b", "c"), default="a")
    cli.add_argument("--software", type=Path, help="local Software Index checkout")
    cli.add_argument("--platform", type=Path, help="local Platform Index checkout")
    cli.add_argument("--disputed", action="store_true", help="select the conflicting manifest")
    for flag in ("stale", "withdrawn"):
        cli.add_argument("--" + flag, action="append", choices=FILES, default=[],
                         help="simulate an unavailable input")
    cli.add_argument("--json", action="store_true", help="show identities, requests and traces")
    args = vars(cli.parse_args())
    verbose = args.pop("json")
    try:
        report = inspect(**args)
    except DataError as error:
        cli.error(str(error))
    if verbose:
        sys.stdout.buffer.write(encode(report))
        return
    print(f"{report['day']} UTC   Runtime day {report['utc_days']}   Platform day {report['calendar']}")
    for label, check in report["checks"].items():
        result = check["answer"]
        status = (", ".join(check["holds"]) if result is None else
                  f"{result['status']}   {result['value']}")
        print(f"{label:<14} {status}")
    print("Execution target withheld. This exercise establishes no compatibility.")
    for reason in report["gaps"].values():
        print("-", reason)


if __name__ == "__main__":
    main()
