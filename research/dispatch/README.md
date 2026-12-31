# Which program saw argument zero?

If `python -m package.worker` exits with an error, did the worker start?
Compare the order of the initializer and worker records with the process
status. For the three worker cases the invocation is identical. The
worker file is present, absent, or changed to exit after reporting entry.

## Pre-run brief · dispatch-1

This offline exercise develops a consumer test for Runtime Index at
`6f6703816fe46fdd2c8d900b2613152c135702f1`. It borrows the question
from [M1](../m1/README.md). Its [manual predictions](../m1/expectations.json)
concern 3.12.0 and 3.13.0. Those editions, M1's default launch profile and
all its original scores stay outside this exercise.

Scope the local comparison to two already available Windows CPython
installations reporting 3.12.16 and 3.13.5 as of 31 December 2026 UTC.
Treat each label as self-reported. For the proposed `execute` question,
the target is the current interpreter, the edition is the exact reported
version, the host is local and uncharacterized, and the mode, options,
phase and synthetic program follow the table. There is no build, host
support or compatibility decision.

### Predictions fixed before running

| Case | Invocation after common flags | First argument in order | Exit |
| --- | --- | --- | --- |
| command | `-c CODE` | `-c` | 0 |
| module | `-m probe_entry` | absolute path to probe_entry.py | 0 |
| command-tail | `-c CODE -I` | `-c` | 0 |
| module-tail | `-m probe_entry -I` | absolute path to probe_entry.py | 0 |
| file | `probe_entry.py` | `probe_entry.py` | 0 |
| pipe | no selector, piped code | empty string | 0 |
| dash | `-`, piped code | `-` | 0 |
| package | `-m probe_pkg` | `-m`, then absolute path to probe_pkg/__main__.py | 0 |
| worker | `-m probe_pkg.worker` | `-m`, then absolute path to probe_pkg/worker.py | 0 |
| missing | `-m probe_pkg.worker` | `-m` only, named missing-module diagnostic | 1 |
| stopped | `-m probe_pkg.worker` | `-m`, then absolute path to probe_pkg/worker.py | 7 |

Expect exactly one argument except for the two tail cases, where `-I`
must be a second argument with isolation still off. Check each module's
spec name separately from the execution name. Require the selected program
to run as `__main__`. The initializer samples one point during package
lookup. It reveals nothing directly about top-level lookup timing.
Compare absolute paths against the fixture layout by exact spelling as
a local control. A different spelling warrants investigation.

### Replay

From a writable local checkout run these commands under each trusted
interpreter. The tests use fabricated traces. Only the second command
launches the experiment.

```sh
python -I -S -B tests/test_dispatch.py
python -I -S -B tools/probe_dispatch.py
```

Use fresh temporary directories under the working directory, empty child
environments, no shell, piped input and a ten-second timeout per child.
The fixed child flags `-E -S -B` exclude Python environment overrides,
site initialization and bytecode writes while allowing local module lookup.
Run the eleven cases forward and backward for 22 launches per interpreter.
The same code records arguments in its first statement before importing
the output formatter. Count only complete matching traces with the expected
status and diagnostics. Keep divergence, unavailable launches and timeouts
separate. A nonzero probe status calls for inspecting the individual rows.

### Evidence boundary

Only the generated programs and their local traces inform this diagnostic.
Keep the JSON and the tool digest privately. Omit raw paths, diagnostic
text and host details. No upstream code acquisition, claim, receipt,
admission or selection is part of this exercise. The
[adoption manifest](../../sces/adoption.json) excludes observed claims.
The [original plan](../RESEARCH_TASK.md) still requires authenticated
builds, matched hosts, fuller capture and independent review. Reopen on
changes to interpreter, inputs, method, evidence or contrary results.
An independent reviewer should freeze expectations and reproduce every
case before comparing traces. Even a full match leaves untested versions,
other loaders, startup customization and other hosts open.

SCES-1.0 uses `software-commons/.github` at
`ab26f278422772f2d9e5d4dd016407d14372a710` with bundle SHA-256
`14da3f31f697ab828d4a4560f060dbe511861020db54bea7bc531e20ea0855ce`.
The [domain review](../../ADOPTION.md) governs any protected follow-up.
