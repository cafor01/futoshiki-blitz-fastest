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
queue.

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
Defaults are `/input` and `/output`. Input is read from the file, not stdin;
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

The final fresh-process benchmark used one warmup and **11 measured runs per
file**. Times are milliseconds; CPU is the median user-plus-system CPU time
and wall time includes scheduling delays on this shared machine.

| File / batch | Puzzles | Median CPU | Median wall | Maximum wall |
| --- | ---: | ---: | ---: | ---: |
| `ex1-brief` | 1 | 19.63 | 21.16 | 32.80 |
| `ex2-edges` | 9 | 21.78 | 21.99 | 25.43 |
| `p1-practice` | 31 | 26.23 | 26.46 | 30.79 |
| Extra clues | 25 | 23.20 | 23.44 | 30.65 |
| Hard 8×8 | 8 | 22.56 | 22.81 | 24.81 |
| Many-inequality 8×8 | 20 | 25.14 | 25.50 | 57.31 |
| Minimal 8×8, batch A | 32 | 28.04 | 29.79 | 41.59 |
| Minimal 8×8, batch B | 32 | 26.35 | 26.58 | 45.41 |
| Mixed sizes, batch A | 30 | 24.94 | 25.12 | 96.17 |
| Mixed sizes, batch B | 30 | 25.56 | 26.11 | 28.07 |
| Mostly 7×7 | 30 | 23.35 | 23.62 | 30.25 |
| No inequalities | 30 | 23.79 | 24.47 | 26.98 |
| Small mixed sizes | 24 | 20.65 | 20.92 | 22.04 |

The slowest measured synthetic run was **0.0962 seconds**, well below the
1.9-second cap on this machine. A separately measured do-nothing Python process
used 19.55 ms median CPU over 31 runs. Timings above include startup and have
not had that control subtracted. Reports are `../work/final-public.json` and
`../work/final-synthetic.json`.

Optimization proceeded through multiple measured iterations. In-process CPU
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

To reproduce the local checks from the parent workspace:

```sh
python3 work/generate.py
python3 work/fuzz.py
python3 work/validate_corpus.py
python3 work/validate.py --reps 11 --report work/final-public.json
python3 work/validate.py --inputs work/data/input \
  --references work/data/reference --reps 11 --report work/final-synthetic.json
```

The public examples are used only for validation. The hidden tests are
unavailable and have not been run. Local measurements are evidence about the
tested corpus, not a guarantee of hidden-test performance or leaderboard rank.

## License

MIT, copyright cafor01. See [LICENSE](LICENSE).
