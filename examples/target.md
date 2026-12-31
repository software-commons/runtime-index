# Can these answers describe the same execution target?

An example passes a launch check on day 14. A second example finds an
engine in a suite. A third checks a platform date. Before combining the
answers, compare the day, build and host each question actually names.

This offline exercise never authorizes an execution or infers real product
support. It combines two synthetic inputs with an optional internal
candidate for inspection only. The [execution target requirements](../ADOPTION.md#external-scope)
remain open.

## Start with one build

Use Python 3.12 and set `READER` to the trusted clean checkout of
[Commons Engine 1.1.1][engine] as in [the adoption guide](../ADOPTION.md).
Run from the Runtime Index root in a POSIX shell.

~~~sh
set -eu
test "$(git -C "$READER" rev-parse HEAD)" = a86b40ced8a6c064b47033a14bcfcbd16f16a35f
export PYTHONPATH="$READER"
python -B examples/target.py 1970-01-15
python -B examples/target.py 1970-01-19 --profile b
~~~

The [build exercise](../research/build-profile/README.md) counts integer
UTC days since 1970-01-01. January 15 is day 14. On January 19, profile
`b` still accepts a launch but its bundled component interval has ended.
The program reports unavailable inputs separately. No other checkout is
needed to repeat the local checks.

## Add two optional inputs

Use permitted, trusted, unchanged local copies of the [Software
fixture][software] and [Platform candidate][platform]. Set `SOFTWARE`
and `PLATFORM` to their absolute checkout paths. Retain both owners'
terms and notices. Keep the Platform input and its results private.
No peer code is loaded.

~~~sh
test "$(git -C "$SOFTWARE" rev-parse HEAD)" = b918c068c74e23b1a8ec606ae7958106c2d6d4a5
test "$(git -C "$PLATFORM" rev-parse HEAD)" = a0ce9379a572382aa6ad43ec822988edee1cf9cc
python -B examples/target.py 2026-10-13 --software "$SOFTWARE" --platform "$PLATFORM"
python -B examples/target.py 2026-10-14 --software "$SOFTWARE" --platform "$PLATFORM" --json
python -B examples/target.py 1970-01-15 --software "$SOFTWARE" --profile c --disputed
python -B examples/target.py 2026-10-13 --software "$SOFTWARE" --platform "$PLATFORM" --withdrawn software
python -B examples/target.py 2026-10-13 --software "$SOFTWARE" --platform "$PLATFORM" --stale platform
python -B tests/check_target_peers.py "$SOFTWARE" "$PLATFORM"
~~~

| Row | How to read it |
| --- | --- |
| window | Host interval for the selected synthetic profile. The end is excluded. |
| launch | The same profile, day and host with the product, build, edition, configuration, mode and feature required by the example. |
| library | Availability of one specific library and revision on the same day. |
| manifest | Does the Software example accept `runner` 4.2 build `r17` inside `tools` 12? |
| literal | Repeat the manifest question with the Runtime build spelling. Failure cannot exclude an alias or a different package. |
| availability | The Platform candidate's `available` rule for `p7ec1` on the same day. This tests the standard interval, including its end. It supplies no ABI or installation decision. |

Read the two October reports side by side. The Platform reader uses
YYYYMMDD and the build example uses 20,739 and 20,740. Never compare
the two integer encodings directly. This exercise uses the [common
reader's calendar range][calendar] of 2000 through 2100 and withholds
that query outside it. The [Platform replay][pair] supplies the date pair.

With `--disputed`, the literal build check can return false while
retaining a conflict about the component release. The disagreement
still matters. Inspect `checks.literal.answer.unknown` in the JSON.
Each executed check includes the original Engine answer, evidence trace
and typed inputs. An unavailable call has a null answer and explicit
reasons. The flags `--withdrawn` and `--stale` simulate local holds.
Neither flag modifies a document.

## Why the combined answer stays withheld

* No Software binding identifies the synthetic product release and build
  as a component in this particular suite.
* No Platform binding resolves synthetic host `abi-1` to a supported
  environment for that build. A shared date cannot supply one.
* The literal label `lang-2` provides no independently qualified Language
  edition or semantics. This example makes no Language query.

The program checks exact file bytes before interpretation. For Platform
it also checks the pinned manifest, every listed input and the local
selection advisory path. It cannot check a live withdrawal, rights,
freshness or authority. A new input or interpretation requires updated
pins and review of the affected mappings, evidence, rights and tests.
No processor, execution concept or specification is asserted. Any such
extension must address the relevant conditional inputs.

[engine]: https://github.com/software-commons/commons-engine/tree/a86b40ced8a6c064b47033a14bcfcbd16f16a35f
[software]: https://github.com/software-commons/software-index/tree/b918c068c74e23b1a8ec606ae7958106c2d6d4a5/fixtures/resolve-bundled-runtime
[platform]: https://github.com/software-commons/platform-index/tree/a0ce9379a572382aa6ad43ec822988edee1cf9cc
[calendar]: https://github.com/software-commons/platform-index/blob/a0ce9379a572382aa6ad43ec822988edee1cf9cc/docs/operations.md
[pair]: https://github.com/software-commons/platform-index/blob/a0ce9379a572382aa6ad43ec822988edee1cf9cc/tools/rehearse.py
