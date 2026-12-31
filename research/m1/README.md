# Argument zero at entry to a CPython program

The [four findings](../../README.md#what-does-the-selected-program-see)
cover the first final release of each of two minor versions. They answer
one textual question in the [research plan](../RESEARCH_TASK.md). Both
manuals distinguish a command string from a file located by module name.
The word *entry* refers here to the initial value presented to the selected
program. The manuals supply no instruction-level timing guarantee.

The comparison assumes a direct non-interactive launch without extra flags,
trailing arguments, Python environment overrides or earlier argument
mutation. The module case assumes a valid top-level name and an ordinary
source file found by the standard loader. A package initializer may run
before the target code. Treat that case, a missing module, a custom loader
and a precompiled module separately. No experiment was run or graded.

## Follow one finding

1. Start at the [3.12.0 module claim](../../sces/records/claim/m1-712619c026db4415a42f435f652ca52e--1.json).
   Its [manual dependency](../../sces/records/dependency/m1-712619c026db4415a42f435f652ca52e-cmdline--1.json)
   names the [source edition](../../sces/records/source/m1-py12-cmdline--1.json).
   The recorded locator identifies the complete source file.
2. Compare the [author's assessment](../../sces/records/verification/m1-712619c026db4415a42f435f652ca52e-research--1.json)
   with the [reviewer's assessment](../../sces/records/verification/m1-712619c026db4415a42f435f652ca52e-review--1.json).
   The two executions used the same model family. They independently
   opened the same upstream sources, which still share one origin.
3. Check [disposition revision 2](../../sces/records/disposition/m1-712619c026db4415a42f435f652ca52e-state--2.json).
   The candidate files preserve the original intake state. The revision
   records subsequent review of this claim. Neither authorizes selection.

## Verify a local source copy

Use a complete, unmodified copy of the file identified by the source
record. Preserve its original line endings. From the repository root,
supply the source ID and the path to that file.

```sh
python -I -B tools/check_m1_citations.py m1-py12-cmdline /path/to/cmdline.rst
```

The offline check compares the complete file and the cited slices with
the [ranges](ranges.json). Line numbers include both endpoints. Byte
offsets include the start and exclude the end. It covers the 21 files
with line ranges. The remaining two objects are Git tag metadata with
field citations. This check cannot authenticate a publisher, establish
rights or verify the interpretation. The upstream files remain subject
to their own terms. See the [project notice](../../NOTICE).

## Review and limits

The [original inventory](inventory.json) precedes the author's
[expectations](expectations.json). The [independent freeze](../../sces/artifacts/runtime-m1/review-freeze.json)
precedes the [comparison](../runtime-m1/review/comparison.json). Both
readings agree on the four entry values. They also considered 34 boundary
predictions. Those predictions remain ungraded. In particular, the name
of a package's executable submodule and a path to its file answer
different questions.

The reviewer reproduced all 51 ranges and examined all 39 dependency
links. One assessment label differs. The author treated a
[later change to lookup wording](https://github.com/python/cpython/commit/8494bcf69e1cfc5f0565917d044620141b26a438)
as inapplicable to the release text. The reviewer examined the correction
as context and found it insufficient to support the historical claim.
Both exclude that change from direct support.

Eight of 63 [chronology rows](chronology.json) have unresolved differences
between a schedule date and an API day label. Neither first-final anchor
is among them. The [maintenance comparisons](maintenance.json) cover
specific chapter histories. Missing history, corrections, binary contents,
host profiles, rights and observations remain open. Recheck on any trigger
in the records and by 29 January 2027 at 00:00 UTC.
