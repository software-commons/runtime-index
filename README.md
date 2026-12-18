# Runtime Index

Runtime Index is intended to identify versioned execution targets for comparing implementation behavior. It will make this knowledge independently usable by software researchers and practitioners, with the distinctions needed to interpret and compare it.

## Development status

This repository is in preparation for development. The descriptions and examples below describe intended scope; they do not assert that a dataset, implementation, research result, qualification process, or release exists.

## Purpose

Identify versioned execution targets for comparing implementation behavior. This domain merits independent stewardship because its identities, evidence, revisions, and maintenance cadence differ from those of its neighbors. A completed index should let a reader identify the relevant subject, distinguish its variants and conditions, trace its evidence, and understand where the answer is unknown. Software Commons can reuse that reference across domains; engineers can use it to make decisions without conflating different meanings or contexts.

## Information coverage

The intended inventory includes: Engine modes, language bindings, execution profiles, libraries supplied by the runtime, enabled features, host conditions and support windows for a specific target. Records should preserve stable identities and aliases, applicable classifications and relationships, source editions, version or time boundaries, historical changes, and conditions that affect interpretation. Where quantities or results are relevant, record their units, method, context and uncertainty rather than treating a bare value as universal. Expected evidence includes runtime manuals and release notes, implementation matrices and environment-specific verification.

## Examples

These are illustrative modeling examples, not qualified research findings:

- Two execution modes of the same engine can differ in enabled features and host conditions.
- A result observed in one engine mode cannot automatically establish behavior in another mode.

## Scope and ownership boundaries

Software owns the engine as a product. Runtime owns the execution contract. Publish an independent target inventory for Atlas and conformance consumers. Keep product build tooling in Software. References to entities governed elsewhere should identify the owner and immutable release or revision; they do not transfer authority. Distinguish an external source citation from a cross-index data dependency.

## Dependencies

Required inputs apply to the named cross-index output at the proposed scope, not to all independent research. Conditional inputs become necessary for the specific assertion or question that activates them. An external source can be consulted without requiring a Commons release.

### Required upstream data

- [language-index](https://github.com/software-commons/language-index) — language edition or execution semantics.
- [software-index](https://github.com/software-commons/software-index) — engine product and release.
- [platform-index](https://github.com/software-commons/platform-index) — supported target environment.

### Conditional upstream data

- [specification-index](https://github.com/software-commons/specification-index) — execution specifications.
- [computing-concept-index](https://github.com/software-commons/computing-concept-index) — execution concepts.

### Independent external evidence

Runtime manuals and release notes, implementation matrices and environment-specific verification.

### Direct downstream consumers

- [integration-index](https://github.com/software-commons/integration-index) — runtime requirements.
- [observation-index](https://github.com/software-commons/observation-index) — engine mode.
- [software-atlas](https://github.com/software-commons/software-atlas) — runtime behavior.

## Evidence and methodology

Future work should identify authoritative primary sources for each kind of claim, inspect exact editions and relevant passages, and record provenance, scope, conditions and reuse restrictions. Claims need stable identities and revisions, explicit evidence and independent verification; preserve conflicting evidence and distinguish unknown, untested and inapplicable from negative results. Explain discovery methods, coverage, exclusions and remaining gaps without implying completeness. Publish reproducible versioned outputs with immutable references and qualification evidence only when applicable gates have been satisfied.

The [index policy](https://github.com/software-commons/.github/blob/main/docs/INDEX_POLICY.md), [index repository standard](https://github.com/software-commons/.github/blob/main/docs/standards/INDEX_REPOSITORY_STANDARD.md), and [evidence standard](https://github.com/software-commons/.github/blob/main/docs/standards/EVIDENCE_STANDARD.md) govern future work. SCES adoption is required before substantive research. This charter does not claim those controls have already been implemented or passed.

## Relationship to Software Atlas

[Software Atlas](https://github.com/software-commons/software-atlas) is intended to use independently versioned knowledge to compare existing alternatives and evaluate opportunities for improvement. For example, two execution modes of the same engine can differ in enabled features and host conditions. Atlas would combine the applicable evidence with a user's requirements and scenario, retaining uncertainty rather than treating this example as a finding.

## Related repositories

- [language-index](https://github.com/software-commons/language-index) — Describe languages, dialects and editions and the conditions under which features hold.
- [software-index](https://github.com/software-commons/software-index) — Identify available products and the capabilities actually offered in each configuration.
- [platform-index](https://github.com/software-commons/platform-index) — Identify the environment in which a product can execute.
- [specification-index](https://github.com/software-commons/specification-index) — Identify an authoritative document independently of what it describes.
- [Software Commons governance](https://github.com/software-commons/.github) — shared mission, policies and standards.
