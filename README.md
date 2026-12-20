# futoshiki-blitz-fastest

[![make.fun · u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/cafor01/futoshiki-blitz-fastest/rank.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/cafor01/futoshiki-blitz-fastest/reward.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

A deterministic Futoshiki solver for batches of Latin-square puzzles of sizes
4 through 8. The submission is one Python file and uses only the standard
library. Inequalities may connect any two cells.

## Approach

Each cell carries a bitmask of possible values. A queue propagates changes:
singletons remove their value from row and column peers, and every strict
inequality propagates both endpoints' bounds even when neither is filled.
Dirty row and column units are checked for missing values and hidden singles.
All deductions run to a fixed point before branching. Geometry and mask lookup
tables are cached across puzzles of the same size.

Before propagation, longest paths through the inequality graph bound each
cell's minimum and maximum. This pass is skipped when there are no
inequalities. A boolean array avoids duplicate entries in the propagation
queue. Empty inequality adjacency lists skip both iteration and bound lookups.
Dirty-unit scans track values in unresolved cells, so they avoid a second scan
when all unique values are already fixed singletons.

Puzzles without inequalities use a separate propagation function that omits
edge checks and graph allocation. It retains the same singleton, hidden-single,
and unit-union deductions and the same deterministic search order.

Search branches on a cell with the fewest candidates, tries values in a
deterministic ascending order, and backtracks on contradiction. Branches copy
the domain list; this was faster than trail-and-undo bookkeeping in local
tests. Output consists of one space-separated row per line, with a final LF
and no blank separators.

## Run

From the directory containing `main.py`:

```sh
MAKEFUN_INPUT_DIR=/absolute/path/to/input \
MAKEFUN_OUTPUT_DIR=/absolute/path/to/output \
python3 -P -s main.py
```

The input directory must contain one `<id>.in` file. The solver writes
`<id>.out` to the output directory, creating that directory if necessary.
Unset or empty directory variables default to `/input` and `/output`.
Input is read from the file, not stdin;
the working directory need not contain the input or the program.

Python 3.13 is the target runtime. No packages, network access, generated
tables, or companion modules are needed.

## Validation and benchmarks

Validation tools and generated data live outside the submission, in `../work/`.
No kit CLI, network service, or hidden data was used.

- All three public files (`ex1-brief`, `ex2-edges`, `p1-practice`), totaling
  41 puzzles, match their reference files byte for byte.
- A deterministic independent generator produced 120 distinct minimal puzzles:
  8 of size 4, 16 each of sizes 5, 6, and 7, and 64 of size 8. Rows are generated
  by randomized matchings, rather than only permuting a cyclic Latin square.
  Of these puzzles, 39 have no inequalities. A separate solver counts up to two
  solutions; it checked uniqueness during 9,462 attempted clue removals, and
  confirmed that deleting each of the 2,368 retained clues gives two solutions.
- Eight generated 8×8 puzzles still require guesses after the published
  reference deductions plus failed-value probing to a fixed point. These form
  the dedicated eight-puzzle hard batch. The hidden tests' additional
  million-tries-in-eight-orders criterion was not reproduced.
- Another 25 variants add four givens to minimal puzzles. Ten synthetic batches
  contain 261 puzzle occurrences, including two distinct 32-puzzle 8×8 batches,
  no-inequality and mixed-size cases, and the hard batch. The batches overlap;
  they do not represent 261 independently generated puzzles. Every distinct
  minimal puzzle was also checked separately against its known solution.
- Regression checks cover all 576 complete 4×4 Latin squares, 600 seeded
  partial 4×4 puzzles checked against the exhaustive Latin-square oracle,
  and 200 forced puzzles of sizes 4–8 with arbitrary-pair inequalities,
  duplicate constraints, long chains, and no givens. The independent uniqueness
  counter also matches the exhaustive oracle on all 600 partial puzzles.
  Five inconsistent-input regressions are rejected.

Measurements use local CPython **3.12.3** on Linux x86-64. Python 3.13 was not
available on PATH, so compatibility with that interpreter is based on the use
of supported standard-library APIs and syntax, not an actual 3.13 execution.
Fresh-process timings include interpreter startup, parsing, solving, and output.
Each run uses `python3 -P -s` from a working directory outside the submission;
outputs are checked for validity, exact reference bytes, and repeatability.

The final fresh-process benchmark used one warmup and **15 measured runs per
file**. Times are milliseconds; CPU is the median user-plus-system CPU time
and wall time includes scheduling delays on this shared machine.

| File / batch | Puzzles | Median CPU | Median wall | Maximum wall |
| --- | ---: | ---: | ---: | ---: |
| `ex1-brief` | 1 | 19.27 | 19.43 | 26.35 |
| `ex2-edges` | 9 | 21.21 | 21.61 | 24.85 |
| `p1-practice` | 31 | 25.79 | 26.10 | 29.82 |
| Extra clues | 25 | 23.82 | 24.06 | 37.46 |
| Hard 8×8 | 8 | 23.87 | 24.11 | 26.15 |
| Many-inequality 8×8 | 20 | 25.69 | 25.97 | 31.58 |
| Minimal 8×8, batch A | 32 | 26.83 | 27.03 | 57.61 |
| Minimal 8×8, batch B | 32 | 25.88 | 26.09 | 29.76 |
| Mixed sizes, batch A | 30 | 24.43 | 24.67 | 26.74 |
| Mixed sizes, batch B | 30 | 24.62 | 24.85 | 26.58 |
| Mostly 7×7 | 30 | 21.60 | 21.79 | 22.78 |
| No inequalities | 30 | 21.69 | 21.91 | 22.43 |
| Small mixed sizes | 24 | 20.12 | 20.34 | 24.84 |

The slowest measured synthetic run was **0.0576 seconds**, well below the
1.9-second cap on this machine. A separately measured do-nothing Python process
used 19.55 ms median CPU over 31 runs. Timings above include startup and have
not had that control subtracted. Reports are `../work/round2-final-public.json`
and `../work/round2-final-synthetic.json`. These are local timings, not grader
measurements, and should not be compared across sessions as paired trials.

The initial optimization proceeded through multiple measured iterations.
The following table records that earlier experiment, before the review-driven
changes described below. In-process CPU
measurements isolate solving from interpreter startup. Each candidate was
checked against all public references and all 120 generated solutions. The
synthetic comparison used 30 repetitions of the 120-puzzle corpus and 50 of
the hard and no-inequality batches; these are mean CPU times in milliseconds.

| Candidate | All 120 | Hard eight | No-inequality 30 | Decision |
| --- | ---: | ---: | ---: | --- |
| Initial queue solver | 18.759 | 3.501 | 3.870 | Baseline |
| Queue deduplication | 18.076 | 3.453 | 3.591 | Retain component |
| Naked pairs | 21.302 | 4.220 | 4.220 | Reject overhead |
| Trail and rollback | 20.122 | 3.759 | 4.045 | Keep domain copies |
| Skip empty-edge bound passes | 19.662 | 3.494 | 3.715 | Retain component |
| MRV ties by inequality degree | 21.677 | 5.211 | 4.436 | Reject |
| Deduplication plus empty-edge shortcut | 17.527 | 3.523 | 3.632 | Selected |

The first public-only iteration found deduplication slower (7.48 versus
7.18 ms for 41 puzzles); the broader synthetic corpus justified retaining it.
The second iteration tried naked pairs: public search nodes fell from 215 to
184, but CPU rose to 8.92 ms. Trail rollback and inequality-degree tie-breaking
also lost. The selected combination reduced corpus mean CPU by about 6.6%;
the hard-eight mean was essentially unchanged. These local microbenchmarks do
not establish a statistically significant advantage on make.fun's graders.
Detailed iteration evidence and experimental variants remain in `../work/`,
outside the three-file submission.

### Second-model review: measured decisions

Every actionable review suggestion was implemented as a local experimental
variant or checked as an already-present behavior. All variants were checked
against the 41 public and 120 generated solutions. Solve-only timings below
are median CPU milliseconds from 30 randomly interleaved repetitions on the
same interpreter. Small, mixed results are not treated as improvements.

| Proposal | Public 41 | Corpus 120 | Decision |
| --- | ---: | ---: | --- |
| Current pre-review solver | 6.914 | 17.546 | Comparison baseline |
| Trail undo instead of domain copies | 7.818 | 20.468 | Reject; keep copies |
| Reuse queue markers with epoch stamps | 6.933 | 17.590 | Reject; no reliable gain |
| Reuse queue markers, clean up in `finally` | 6.896 | 17.570 | Reject; mixed result |
| Bind `queue.append` / `pop` locally | 7.026 | 17.535 | Reject; no consistent gain |
| Bind domain `__getitem__` / `__setitem__` | 8.200 | 20.933 | Reject overhead |
| Guard empty successor/predecessor lists | 6.736 | 16.944 | Keep; confirm below |
| Pack/unpack per-cell metadata | 7.142 | 18.437 | Reject overhead |
| Restrict hidden-single second scan to unresolved values | 6.802 | 17.035 | Keep; confirm below |
| Eagerly reject multi-unique domains even if unchanged | 7.229 | 18.370 | Reject; only earlier contradiction detection |
| MRV using `range` and indexed domains | 6.891 | 17.486 | Keep existing `enumerate`; marginal |
| MRV using `int.bit_count()` | 6.987 | 17.653 | Keep count lookup table |
| MRV using both range and bit-count | 6.873 | 17.530 | Reject; no consistent useful gain |
| MRV ties by inequality degree | 8.281 | 19.250 | Reject |

The two retained changes were confirmed together in **80 interleaved
repetitions**, including the hard-eight and no-inequality batches:

| Dataset | Pre-review median CPU | Revised median CPU | Reduction |
| --- | ---: | ---: | ---: |
| Public 41 | 7.045 ms | 6.582 ms | 6.6% |
| Corpus 120 | 17.878 ms | 16.415 ms | 8.2% |
| Hard eight | 3.536 ms | 3.312 ms | 6.3% |
| No inequalities, 30 | 3.407 ms | 3.087 ms | 9.4% |

Adding range-based MRV to that combination changed the public/corpus medians
only to 6.546/16.389 ms; this sub-1% difference did not justify another change.
These are repeatable local measurements, not a significance claim about
Python 3.13 or the competition graders. Evidence is in `../work/review-perf.json`
and `../work/review-perf-confirm.json`.

Correctness, input handling, and output proposals were also evaluated:

- **Duplicate inequalities were already correct.** The adjacency lists retain
  every duplicate, so indegree is decremented as many times as it is incremented.
  All 119 public/corpus puzzles with inequalities pass with every edge tripled.
  Set deduplication changed public/corpus solve medians from 6.880/17.569 to
  7.032/17.861 ms; order-preserving deduplication gave 6.965/17.535 ms. Neither
  was retained: no correctness repair and no consistent performance win.
- **Hidden singles and inequality masks were sound.** All 50,625 four-cell
  nonempty-domain combinations were checked against the 24 value permutations;
  no valid assignment is pruned, and the optimized hidden-single scan makes
  identical deductions. Checking 491 lookup masks and all 86,309 domain pairs
  for sizes 4–8 confirms that bound pruning removes exactly the unsupported
  values for each strict binary inequality. Interior holes need no extra
  binary arc-consistency work for this relation. An unchanged multi-unique
  domain can delay contradiction detection; search remains complete.
- **Explicit given-range validation was not needed for the contract.** The
  current solver already rejects all 20 tested negative/too-large givens with
  `ValueError`. A range guard changed public/corpus solve medians to
  6.941/17.730 ms versus 6.880/17.569 ms. No guard was added.
- **Sorting filenames and improving the empty-directory error were rejected.**
  The contract supplies exactly one input file; no input or multiple inputs
  are outside it. Selecting from a sorted list took 7.420 microseconds versus
  7.300 for the current method. Whole-main public/synthetic medians were mixed:
  7.835/48.235 ms versus 7.865/48.689 ms. There is no valid-input correctness fix
  or dependable speed gain, and output remains deterministic for valid inputs.
- **Keep the existing parser and output joins.** Formatting the public and
  corpus solutions alone took 0.884 ms using list slices and `map(str)`, versus
  1.067 ms with indexed generators and 0.943 ms after conversion to a memoryview.
  Whole-main public/synthetic medians were 7.865/48.689 ms for the baseline,
  8.055/47.857 ms for indexed output, and 8.113/47.710 ms for memoryviews: mixed,
  not reliable improvements. A separate 24-run experiment found preallocated
  rows at 8.047/48.336 ms and puzzle chunks at 8.064/48.162 ms versus
  8.149/48.129 ms for its baseline. Both lost on synthetic files, so neither
  was retained. `map(int, data.split())` was already present.

The whole-main experiments run every public file and every synthetic batch,
with actual file I/O and byte-exact checks. They use 11 interleaved measured
repetitions (24 for the preallocation/chunk experiment), without interpreter
startup; solve-validation candidates use 30. Detailed results are in
`../work/review-checks.json`, `../work/review-io-extra.json`, and
`../work/review-validation.json`. Full public, corpus, fuzz, and review-specific
checks were rerun after integrating the two solver changes.

### Round-two Gemini and GPT review

The round-two proposals were measured against commit `1001abb`, including
the existing empty-adjacency and hidden-single optimizations. Every variant
matched the 41 public and 120 generated solutions. The first comparison used
30 randomly interleaved solve-only CPU repetitions; these are median times.

| Proposal | Public 41 | Corpus 120 | Hard eight | Decision |
| --- | ---: | ---: | ---: | --- |
| Round-two baseline | 6.594 ms | 16.509 ms | 3.339 ms | Comparison |
| Trail undo | 7.610 ms | 19.477 ms | 3.821 ms | Reject; keep copies |
| Reusable queue epoch markers | 6.680 ms | 16.843 ms | 3.387 ms | Reject |
| Slice/save/restore domains | 6.748 ms | 16.614 ms | 3.413 ms | Reject |
| Bitset queue, lowest cell first | 7.629 ms | 19.084 ms | 3.830 ms | Reject |
| Bitset queue, highest cell first | 7.263 ms | 18.501 ms | 3.746 ms | Reject |
| Bitset queue plus trail | 8.628 ms | 22.166 ms | 4.311 ms | Reject |
| Cache last propagated inequality bounds per call | 6.736 ms | 16.773 ms | 3.457 ms | Reject bookkeeping cost |
| One outer inequality-mode check | 6.699 ms | 16.857 ms | 3.411 ms | Reject |
| Dedicated no-inequality propagation | 6.620 ms | 16.110 ms | 3.338 ms | Confirm and retain |
| Naked pairs, all sizes | 7.576 ms | 19.088 ms | 4.160 ms | Reject |
| Naked pairs, N >= 6 | 7.601 ms | 19.215 ms | 4.121 ms | Reject |
| Naked pairs, N = 8 only | 7.310 ms | 19.001 ms | 4.156 ms | Reject |
| MRV ties by inequality degree | 7.954 ms | 18.370 ms | 4.904 ms | Reject |
| Explicit unit-index local | 6.665 ms | 16.406 ms | 3.384 ms | Reject mixed result |
| Store `(cell, mask)` snapshots during unit scans | 7.190 ms | 17.670 ms | 3.715 ms | Reject |

The dedicated no-inequality path was confirmed with **80 interleaved
repetitions**. It avoids allocating adjacency lists and removes both adjacency
tests from each queue iteration. On the 30-puzzle no-inequality batch, median
CPU fell from **3.027 to 2.594 ms (14.3%)**; for the full corpus it fell from
**16.312 to 15.908 ms (2.5%)**. Public medians were essentially unchanged,
**6.493 versus 6.491 ms**, as were hard-eight medians, **3.301 versus 3.292 ms**.
The many-inequality batch measured 4.915 versus 4.963 ms, a small regression
with no propagation-logic change on those puzzles. The aggregate corpus gain
and repeatable no-edge gain justified the specialization.

Initializing the no-edge queue with only singletons was also tested while
retaining the initial scan of every unit. Alone it measured 6.540/16.669 ms
for public/corpus; combined with the specialized path it measured
6.512/16.123 ms and 2.787 ms for the no-edge batch. The specialized path with
the original all-cell initial queue was faster, so the queue initialization
was kept. Triples and matching-based all-different deductions were not added
after naked pairs lost even on the hard batch. Peer degree is constant for
fixed N, so adding it or a positive weight to static inequality degree gives
the same tie order as the tested degree heuristic. Existing mask tables,
tuple units/peers, dirty bits, parser, and sole `os` import were kept.

The empty-environment fallback is the one robustness fix retained: both
unset and empty directory variables now use their documented defaults.
Thirty interleaved whole-main repetitions, including real I/O and exact
reference checks, gave public/synthetic medians of **7.664/45.751 ms** before
and **7.566/46.472 ms** after. This is a mixed result, not a speed claim; the
two expressions run once per file and repair the empty-string path failure.
All **nine combinations** of unset, empty, and explicitly set input/output
variables pass with default paths redirected to workspace fixtures. The
integrated solver matches the measured `special_empty_env` variant exactly
apart from comments; its solve-only medians were 6.449/15.847 ms for
public/corpus and 2.608 ms for the no-edge batch in the confirmation run.

Sorting filenames was retested at **7.685/46.049 ms**, and conditional final
LF handling at **7.600/46.634 ms**, versus the same 7.664/45.751 ms whole-main
baseline. Neither consistently wins or fixes a valid contest input: the
contract supplies one file and T >= 1. They remain unchanged. Coordinates
remain trusted zero-based input, invalid puzzles still raise `ValueError`,
and no redundant uniqueness check was added. The claimed need for extra
binary inequality arc consistency was rejected: strict `<` has exactly the
supports already captured by the endpoint bounds, as the 86,309 exhaustive
domain-pair checks establish.

Full public byte comparisons, corpus, fuzz, prior review checks, and the new
fallback checks all pass after integration. Source variants and raw evidence
remain outside the entry in `../work/round2_variants/`,
`../work/round2-perf.json`, `../work/round2-confirm.json`,
`../work/round2-io.json`, and `../work/round2-validation.json`.
These local measurements do not establish Python 3.13 or hidden-test timings.

To reproduce the local checks from the parent workspace:

```sh
python3 work/generate.py
python3 work/fuzz.py
python3 work/validate_corpus.py
python3 work/review_validate.py
python3 work/round2_validate.py
python3 work/validate.py --reps 15 --report work/round2-final-public.json
python3 work/validate.py --inputs work/data/input \
  --references work/data/reference --reps 15 --report work/round2-final-synthetic.json
```

The public examples are used only for validation. The hidden tests are
unavailable and have not been run. Local measurements are evidence about the
tested corpus, not a guarantee of hidden-test performance or leaderboard rank.

## License

MIT, copyright cafor01. See [LICENSE](LICENSE).
