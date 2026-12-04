# Benchmark re-run report (branch `fix/clash-tolerance-rerun`)

Date: 2026-11-25. All numbers in this report come from this branch, re-run on the LBC Slurm cluster.
`main` was not modified.

## Summary

| Check | Result |
|---|---|
| base and opt reproduce the committed `summary.csv` (tolerance 1e-6) | **pass** (13/13 systems each) |
| clash MRAE ≈ 32.8% | **pass**: 32.78% |
| clash ≠ base, optclash ≠ opt | **pass** (every system packs more atoms with the 0.5 Å tolerance) |
| All 4 × 13 conditions finished | **pass** |
| AtomPacker 0.7.0 reproduces the 0.6.2 results | **pass** (base 13/13, clash 13/13, opt 4/13, optclash 4/13) |

`make analyze` (`experiments/analyze.py`) runs these checks and writes `experiments/table2.csv`.

## What was fixed

- **Clash tolerance bug.** In the `clash` and `optclash` configs, `clashing_tolerance` was nested under
  `packing.optimization`, but the code reads it from `packing`. It silently defaulted to 0.0 Å, so the published
  clash results equal base and the optclash results equal opt. The configs are fixed, and unknown config keys
  now raise a `ValueError` (`validate_config`).
- AtomPacker ≥ 0.7.0 (0.6.2 fixes an out-of-memory error for large cages; 0.7.0 renames the `Cage.pack` keyword
  `clashing_tolerance` to `clash_tolerance`, while the config key stays `clashing_tolerance`), `.python-version` = 3.13,
  and an updated `uv.lock`.
- Each condition writes a `time.csv` with per-stage timings (load / cavity_detection / openings / packing) and
  metadata (threads, CPU, host, Slurm job, Python and package versions, timestamp). These are collected into each
  strategy's `performance.csv`.
- `--dry-run` works on all configs. `--resume` (opt-in) skips finished conditions, and `--nthreads` sets the thread count.
- Slurm scripts: `run.sh` (whole pipeline), `experiments/run_condition.sh` (one array task per system) and
  `experiments/run_benchmark.sh` (timing benchmark). Workstation use (`make experiments`, `make benchmark`,
  `make analyze`) is described in the README.

## Table 2 data (all four strategies)

D_vol in Å, RE in %. N_max (maximum atoms that fit in the cavity) does not depend on the strategy; the value shown
is from opt. For Phos-cage, base finds no feasible configuration (N_max is empty in the output and 0 in the manuscript).

| System           |   D_exp (Å) |   N_max | base D_vol (RE %)   |   base N | clash D_vol (RE %)   |   clash N | opt D_vol (RE %)   |   opt N | optclash D_vol (RE %)   |   optclash N |
|:-----------------|------------:|--------:|:--------------------|---------:|:---------------------|----------:|:-------------------|--------:|:------------------------|-------------:|
| CIAC-121-Pt-fcc  |        14   |      68 | 9.42 (-32.7)        |       29 | 10.74 (-23.3)        |        43 | 10.03 (-28.4)      |      35 | 11.07 (-21.0)           |           47 |
| CIAC-121-Pt-hcp  |        14   |      71 | 9.74 (-30.4)        |       31 | 10.43 (-25.5)        |        38 | 10.05 (-28.2)      |      34 | 10.95 (-21.8)           |           44 |
| Cu-MOC-Pt-fcc    |        11.1 |     137 | 10.13 (-8.8)        |       36 | 12.76 (14.9)         |        72 | 11.07 (-0.3)       |      47 | 12.93 (16.5)            |           75 |
| Cu-MOC-Ru-hcp    |        11.4 |     157 | 10.68 (-6.3)        |       47 | 12.14 (6.5)          |        69 | 11.19 (-1.9)       |      54 | 13.01 (14.1)            |           85 |
| MTC1-Pd-fcc      |        19   |      20 | 3.04 (-84.0)        |        1 | 6.32 (-66.7)         |         9 | 5.82 (-69.4)       |       7 | 7.33 (-61.4)            |           14 |
| OB4r-Ag-fcc      |        14.4 |     113 | 11.44 (-20.5)       |       46 | 12.71 (-11.8)        |        63 | 12.43 (-13.7)      |      59 | 13.22 (-8.2)            |           71 |
| PCC-2a-Co-fcc    |        25   |     372 | 15.50 (-38.0)       |      175 | 16.92 (-32.3)        |       228 | 16.09 (-35.6)      |     196 | 17.26 (-30.9)           |          242 |
| PCC-2a-Co-hcp    |        25   |     376 | 15.50 (-38.0)       |      176 | 16.94 (-32.2)        |       230 | 16.01 (-36.0)      |     194 | 17.31 (-30.8)           |          245 |
| PIC-1-Au-fcc     |        19.8 |      88 | 10.90 (-44.9)       |       40 | 11.74 (-40.7)        |        50 | 11.74 (-40.7)      |      50 | 12.68 (-35.9)           |           63 |
| PIC-2-Au-fcc     |        25.5 |     183 | 15.04 (-41.0)       |      105 | 15.55 (-39.0)        |       116 | 15.81 (-38.0)      |     122 | 16.23 (-36.4)           |          132 |
| PIC-3-Au-fcc     |        33.1 |     429 | 20.42 (-38.3)       |      263 | 21.05 (-36.4)        |       288 | 21.10 (-36.3)      |     290 | 21.62 (-34.7)           |          312 |
| PIC-T-Pd-fcc     |        20.6 |     113 | 11.63 (-43.5)       |       56 | 11.97 (-41.9)        |        61 | 12.35 (-40.1)      |      67 | 13.10 (-36.4)           |           80 |
| Phos-cage-Pd-fcc |         8.5 |       7 | 0.00 (-100.0)       |        0 | 3.83 (-54.9)         |         2 | 4.39 (-48.4)       |       3 | 5.52 (-35.0)            |            6 |
| **MRAE (%)**     |             |         | **40.51**           |          | **32.78**            |           | **32.06**          |         | **29.47**               |              |

## Timings

### Environment

| | |
|---|---|
| Hardware | AMD Ryzen 9 3950X (16 cores / 32 threads), 126 GB RAM; Slurm partition `lbc-preempt`, `--exclusive` |
| Threads | 32 (`nthreads`) |
| Nodes | base + opt: dgpu01; clash + optclash: dgpu02; static benchmark: dgpu03 |
| Software | Python 3.13.5, AtomPacker 0.6.2, pyKVFinder 0.9.4, ASE 3.29.0, NumPy 2.2.6, pandas 2.3.2, scikit-learn 1.7.1, joblib 1.5.2, MDAnalysis 2.9.0, Biopython 1.85 |

### Protocol

- **Static packing** (`experiments/benchmark.py`, Slurm job 467901): one Python process; 3 warm-up passes over all
  13 systems, then 5 timed passes; reported as the median and IQR over the 5 passes. Each pass runs in a fresh
  temporary directory. Outputs are in `experiments/benchmark/` (`raw.csv`, `per_condition.csv`, `overall.csv`,
  `per_cage.csv`, `correlation.txt`).
- **Configurational optimization** (42,875 configurations per system): one run per system (`opt` and `optclash`
  in `experiments/parameters/*/performance.csv`), so there is no IQR. Per-configuration time = total / 42,875.

### Overall

| Quantity | Old (paper) | New |
|---|---|---|
| Static packing, mean per system | 13.8 s (single cold run) | **4.3 s** (4.33 s; median full 13-system pass 56.3 s, IQR 3.2 s) |
| Optimization (opt), mean per system | 2824 s | **2890 s** (median 1446 s; 10.4 h for all 13) |
| Optimization (opt), mean per configuration | 0.07 s | **0.07 s** (0.067 s; range 0.004–0.314 s) |
| Optimization + tolerance (optclash), mean per system | n/a | 2893 s (0.067 s per configuration) |
| Static time vs cavity volume | ρ = 0.82 (n = 13) | **Pearson r = 0.89** (n = 13; Spearman ρ = 0.78). Per cage (fcc/hcp twins averaged, n = 10): r = 0.94, ρ = 0.87 |
| Optimization time vs cavity volume | not reported | Pearson r = 0.72 (opt and optclash) |
| Static time split (median full pass) | not reported | packing 30.2 s (54%), cavity detection 19.4 s (34%; 13.5 s of it is PCC-3), openings 5.5 s, load 0.45 s |
| Figure 4 | old timings | regenerated: `docs/performance/performance_plot.png` (averages 4.3 s and 0.07 s/step) |
| Figure 3 | base and opt structures for 13 systems | main text: 4 systems (Co⸦PCC-2a, Pt⸦CIAC-121, Au⸦PCC-2, Pd⸦Phos-cage; fcc) x 4 strategies (`packings-main.png`); all 13 systems x 4 strategies moved to SI Figure S8 (`packings-1.png`). Rendered with `docs/predictions/render_packings.py`, composed with `compose_packings.py` |
| Figure S7 | old timings | regenerated: `docs/performance/runtime_vs_volume.png` (13 points, r = 0.89) |

Both figures were built with the unchanged plotting scripts from `docs/performance/experiments_performance.csv`.
That CSV is now generated by `docs/performance/make_performance_csv.py`: static = benchmark median,
opt = opt re-run, volume = benchmark cavity volume.

### Per system

| System           |   Cavity vol. (Å³) |   Static, old (s) |   Static, median (s) |   Static, IQR (s) |   Cavity det. (s) |   Packing (s) |   opt, old (s) |   opt (s) |   opt (s/config) |   optclash (s) |   optclash (s/config) |
|:-----------------|-------------------:|------------------:|---------------------:|------------------:|------------------:|--------------:|---------------:|----------:|-----------------:|---------------:|----------------------:|
| CIAC-121-Pt-fcc  |                752 |              6.17 |                 1.48 |              0.21 |              0.15 |          1.18 |           1407 |      1446 |           0.0337 |           1422 |                0.0332 |
| CIAC-121-Pt-hcp  |                752 |              1.9  |                 0.62 |              0.02 |              0.15 |          0.31 |            249 |       286 |           0.0067 |            286 |                0.0067 |
| Cu-MOC-Pt-fcc    |               1525 |              4.97 |                 1.59 |              0.01 |              0.45 |          0.85 |            979 |      1006 |           0.0235 |           1006 |                0.0235 |
| Cu-MOC-Ru-hcp    |               1525 |              1.94 |                 0.97 |              0    |              0.45 |          0.22 |            145 |       217 |           0.0051 |            218 |                0.0051 |
| MTC1-Pd-fcc      |                212 |              1.91 |                 0.64 |              0    |              0.24 |          0.29 |            231 |       261 |           0.0061 |            261 |                0.0061 |
| OB4r-Ag-fcc      |               1422 |              2.11 |                 0.85 |              0    |              0.31 |          0.31 |            258 |       300 |           0.007  |            296 |                0.0069 |
| PCC-2a-Co-fcc    |               3062 |             55.01 |                11.5  |              2.49 |              0.57 |         10.36 |          13275 |     13459 |           0.3139 |          13530 |                0.3156 |
| PCC-2a-Co-hcp    |               3062 |              8.46 |                 2.65 |              0.02 |              0.56 |          1.5  |           1819 |      1870 |           0.0436 |           1854 |                0.0433 |
| PIC-1-Au-fcc     |               1104 |             10.7  |                 2.7  |              0.37 |              0.4  |          2.03 |           2514 |      2578 |           0.0601 |           2562 |                0.0598 |
| PIC-2-Au-fcc     |               2289 |             20.74 |                 6.03 |              0.87 |              1.79 |          3.57 |           4511 |      4607 |           0.1075 |           4563 |                0.1064 |
| PIC-3-Au-fcc     |               5386 |             52.9  |                23.33 |              0.1  |             13.54 |          6.78 |           8683 |      8819 |           0.2057 |           8898 |                0.2075 |
| PIC-T-Pd-fcc     |               1226 |             11.02 |                 2.97 |              0.03 |              0.65 |          2.04 |           2516 |      2563 |           0.0598 |           2542 |                0.0593 |
| Phos-cage-Pd-fcc |                 71 |              1.49 |                 0.5  |              0.01 |              0.19 |          0.22 |            132 |       161 |           0.0038 |            172 |                0.004  |

## AtomPacker 0.7.0 check

The results above were computed with AtomPacker 0.6.2. After the requirement was raised to 0.7.0 (from PyPI), the
pipeline was re-run into a scratch folder and every output was compared with the committed 0.6.2 results
(`properties.csv` columns with tolerance 1e-6, plus the structure files).

| Strategy | Systems re-run | Result |
|---|---|---|
| base | 13/13 | identical |
| clash | 13/13 | identical |
| opt | 4/13 (CIAC-121-Pt-hcp, Cu-MOC-Ru-hcp, MTC1-Pd-fcc, Phos-cage-Pd-fcc) | identical |
| optclash | 4/13 (same systems) | identical |

- **Code changes 0.6.2 → 0.7.0** (`git diff 0.6.2 0.7.0`): in `AtomPacker/`, only the keyword rename
  (`clashing_tolerance` → `clash_tolerance`) and docstrings changed. The filtering code (`Cage._filter_clashing_atoms`)
  is unchanged. `pyproject.toml` adds `joblib` as a declared dependency and allows plotly 7, which is only used by `preview()`.
- **Not re-run:** the other 9 opt and 9 optclash systems (~7 h on three nodes). They go through the same `pack()` code
  path as the 4 systems that were checked.
- AtomPacker 0.7.0 from PyPI passes its own test suite (42 tests).
- The `AtomPacker` column of `time.csv`/`performance.csv` still reads 0.6.2, the version that produced the committed results.

## Deviations, caveats and things not done

- **Slurm instead of nohup/workstation.** Runs used `lbc-preempt` (`--exclusive`, 120G, `--requeue`) because
  the `lbc` partition does not exist and the `gui` QoS caps jobs at 16 CPUs. Strategies ran in parallel on two
  nodes (base/opt on dgpu01, clash/optclash on dgpu02), and the static benchmark ran on dgpu03. All three nodes are identical.
- **3 warm-up passes instead of 1.** With one warm-up, the first timed pass still carried a ~4–5 s overhead per
  `pack()` call (joblib/loky worker start-up during the first ~3 min of a process). Those results were discarded and the
  benchmark was re-run with 3 warm-ups.
- **The base/clash single-run times (mean ~9.9 s per system) are cold timings** (each Slurm array task is a new
  process). They are recorded in `performance.csv` for reference but are not used for the paper; the benchmark median is.
- **The optimization timings are single runs** (≈ 10.4 h per strategy), so no repeats or IQR.
- **`--resume` is opt-in.** Without it, a condition's output files are deleted and recomputed.
- **Lock-file updates** beyond AtomPacker: pykvfinder 0.8.3 → 0.9.4 and ase 3.26 → 3.29. The results are identical (base/opt
  match `main`), and a dedicated test showed the same speed with ase 3.26 and 3.29.
- **Small systems are 15–50% slower in optimization than the published run** (e.g. Cu-MOC-Ru-hcp 145 → 217 s;
  large systems are within 1–3%). AtomPacker's per-configuration code, ase, pyKVFinder, NumPy/joblib and start-up
  were ruled out. The likely cause is the old run's Python version (AtomPacker 0.5.4 does not build on 3.13) or its
  unrecorded machine/thread count, which cannot be reproduced. Profiling showed that ~91% of each configuration's time is
  ~1,900 `ase.Atoms.pop()` calls (≈ 39 of 43 ms). A vectorized deletion in AtomPacker would be a large speed-up (not done).
- **AtomPacker version.** The benchmark used 0.6.2; 0.7.0 gives identical results (see "AtomPacker 0.7.0 check"), but
  9 opt and 9 optclash systems were not re-run with it. The paper will cite v1.0.0; re-run `make experiments` and
  `make analyze` with 1.0.0 before bumping the requirement.
- **Not rendered.** The tracked-change Word files (outside this repository) were validated against the OOXML
  schema but not rendered, because LibreOffice and pandoc are not available on the cluster.
- `experiments/logs/` (Slurm logs) is ignored by git (`*.log`).
