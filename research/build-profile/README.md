# A build change on the same day

Use this synthetic example to ask whether the same host can run two builds and whether each supported profile includes a requested library. The three rules use the [proposed input types](../discovery.json) for the [S1 and W1 exercises](../AMENDMENT.md). They leave the original adoption examples intact. The scope begins after a caller has resolved the product release, build, installation profile and evidence bindings to one record.

At day 14, profiles `a` and `b` share the same release, edition and host. Both allow the chosen launch. Only profile `a` lists `text` at revision `r1`. Profile `b` lists `core` at revision `r2`. Changing the requested build or revision while keeping the original profile ID fails the corresponding comparison. A shared label cannot pick the profile.

| Rule | What a true answer requires |
| --- | --- |
| `support-window` | The requested host matches the record and the day falls in its support interval. |
| `execute` | Host support and an exact product, build, edition, mode, feature, installation profile and configuration. |
| `bundled-library` | Host support and an exact build, profile, configuration and revision, with the requested library present during the component interval. |

The examples use integer UTC days from 1970-01-01 and include each start day while excluding each end day. The host interval is [10, 20). The component intervals are [8, 25) for profile `a` and [12, 18) for profile `b`. On day 18 a launch for `b` can succeed while its library check fails. On day 20 even the wider interval for `a` cannot extend host support. Profile `c` has a disputed host. With otherwise matching inputs, all three decisions for it remain unknown.

The component lists are exhaustive by construction. A false result rejects the requested combination. It does not establish removal from a physical archive, import failure or a change of support for a real product. Review status and missing facts remain relevant even when another condition already determines a false value. No real runtime or peer evidence, installation, observation, certification or publication is represented here.

## Replay

Use the [pinned reader and standard](../../ADOPTION.md). From the repository root run the following commands with the same environment as the adoption examples.

```sh
export PYTHONPATH="$READER"
python -B tests/test_build_profile.py
python -B "$STANDARD/tools/qualification/knowledge.py" research/build-profile research/build-profile/cases.json --fixture
```

The [cases](cases.json) list expected inputs, values and status. The [tests](../../tests/test_build_profile.py) add boundary pairs, substitutions, omissions, contradictory and withdrawn evidence, ambiguous aliases and reordered records. The [document](knowledge.json) uses the existing rule profile. For its source digest, compute SHA-256 over UTF-8 JSON of the two-element array containing the records array followed by the complete operations object, with sorted object keys, compact separators and no trailing newline. A new edition and independent review would be needed for materially different rules.
