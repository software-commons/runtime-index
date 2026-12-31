# Runtime Index

Runtime Index is intended to identify versioned execution targets for comparing implementation behavior. It will make this knowledge independently usable by software researchers and practitioners, with the distinctions needed to interpret and compare it.

## Development status

The [adopted review process](ADOPTION.md) includes executable, synthetic examples for execute, bundled-library. The charter below describes intended coverage. Scientific review, qualification and distribution remain open.

## Do these checks refer to the same build?

Try the [offline execution exercise](examples/target.md). Check when a
launch and a bundled library differ, then compare the same day with a
separate platform interval and a suite manifest. The example explains
why an execution target still needs independent bindings.

## What does the selected program see?

Consider a command string and an ordinary module launched by name. A
launcher may know the module name before it finds the file. That makes
the time at which a reader asks for `sys.argv[0]` important.

| CPython manual | Command string at entry | Ordinary source module at entry |
| --- | --- | --- |
| [3.12.0](https://github.com/python/cpython/blob/0fb18b02c8ad56299d6a2910be0bab8ad601ef24/Doc/using/cmdline.rst#L62-L108) | [`-c`](sces/records/claim/m1-7b0c52e743974952885bb63fd5b1eaaf--1.json) | [Full path to the module file](sces/records/claim/m1-712619c026db4415a42f435f652ca52e--1.json) |
| [3.13.0](https://github.com/python/cpython/blob/60403a5409ff2c3f3b07dd2ca91a7a3e096839c7/Doc/using/cmdline.rst#L63-L109) | [`-c`](sces/records/claim/m1-bfda5c5f965d46f8b496b8866f8ecb55--1.json) | [Full path to the module file](sces/records/claim/m1-97cd1d8261ac4c91bf67a8ff2102e155--1.json) |

The manuals place `-m` itself in the lookup phase. The four cells above
are provisional readings of release texts for successful dispatch with
[restricted inputs](research/m1/scope.json). They do not establish an
exact path spelling, a working installation or an observed result.
See the [study and replay instructions](research/m1/README.md) for
exclusions, verification and open questions.

## Purpose

Identify versioned execution targets for comparing implementation behavior. This domain merits independent stewardship because its identities, evidence, revisions, and maintenance cadence differ from those of its neighbors. A completed index should let a reader identify the relevant subject, distinguish its variants and conditions, trace its evidence, and understand where the answer is unknown.

## Information coverage

The intended inventory includes: Engine modes, language bindings, execution profiles, libraries supplied by the runtime, enabled features, host conditions and support windows for a specific target. Records should preserve stable identities and aliases, applicable classifications and relationships, source editions, version or time boundaries, historical changes, and conditions that affect interpretation. Where quantities or results are relevant, record their units, method, context and uncertainty rather than treating a bare value as universal. Expected evidence includes runtime manuals and release notes, implementation matrices and environment-specific verification.

## Examples

These are illustrative modeling examples, not qualified research findings:

- Two execution modes of the same engine can differ in enabled features and host conditions.
- A result observed in one engine mode cannot automatically establish behavior in another mode.

## Scope limits

Describe execution contracts and independent targets for conformance checks. Exclude product inventories and build tooling.

[Software Commons knowledge architecture](https://github.com/software-commons/.github/blob/main/docs/KNOWLEDGE_ARCHITECTURE.md)

## Evidence and methodology

Future work should identify authoritative primary sources for each kind of claim, inspect exact editions and relevant passages, and record provenance, scope, conditions and reuse restrictions. Claims need stable identities and revisions, explicit evidence and independent verification; preserve conflicting evidence and distinguish unknown, untested and inapplicable from negative results. Explain discovery methods, coverage, exclusions and remaining gaps without implying completeness. Publish reproducible versioned outputs with immutable references and qualification evidence only when applicable gates have been satisfied.

The [index policy](https://github.com/software-commons/.github/blob/main/docs/INDEX_POLICY.md), [index repository standard](https://github.com/software-commons/.github/blob/main/docs/standards/INDEX_REPOSITORY_STANDARD.md), and [evidence standard](https://github.com/software-commons/.github/blob/main/docs/standards/EVIDENCE_STANDARD.md) govern future work. SCES adoption is required before substantive research. Verify the protected checks against each candidate before relying on them.

## License and attribution

For authorized original contributions, [Apache-2.0](LICENSE) covers code and tests. [CC BY 4.0](LICENSE-DATA) covers data and documentation. Credit Software Commons Runtime Index contributors and retain individual credits. See [NOTICE](NOTICE) for attribution, exclusions and upstream terms. Existing grants and specific notices remain in effect.
