---
name: hotpot-experiment
description: How to write, run or change the experiments of the hotpot knapsack project (generator, OPT, scenario runner, analysis) so every number in the experiment chapter is reproducible from a seed and a commit; frozen defaults, check_feasible before writing, append and resume, pilot first, honest statistics. Use before you touch experiments/, data/instances/, data/opt.csv, results/ or reports/, and before reporting any experimental number.
---

The experiment chapter is graded (column C-Experiments, and the experiment chapter of the report). A number that cannot be regenerated is worth nothing at the defence. The method is `docs/08-thuc-nghiem-chuong4.md`; the data is `docs/06-du-lieu.md` section 3. This skill says how to keep it honest.

## 1. Before running anything

- The algorithms are imported from `hotpot/`; the experiments never reimplement or patch them (AGENTS.md P2). A bug found in an algorithm is an issue for its owner, and every affected run is redone after the fix.
- Default parameters are those of `experiments/configs/scenarios.yaml` and `docs/08` section 6. **Once KB1 to KB3 have started they are frozen** (P8). Changing one means deleting the affected rows and running again; record why with `hotpot-record-decision`.
- Every random choice has a seed: the generator uses `numpy.random.default_rng([n, people, score_code, tight_code, seed])`; ABC runs use seeds 1 to 30 (P7).
- Open questions that `docs/06` section 3.3 and `docs/10` section 1 leave to the team (formulas `weak`, `strong`, `both`; D4 or not; PuLP or OR-Tools) are settled by the leader before datasets are generated. Do not choose one silently (R20).

## 2. Running

- **Pilot first**: `python -m experiments.run --scenario <KB> --pilot` (2 instances per size, 3 seeds). Read its output, estimate the full time, fix errors, then run in full.
- `run.py` appends one row per run to `results/results.csv` with exactly the columns of `docs/08` section 9, and skips keys already present (scenario, instance_id, algorithm, params, run_seed), so a stopped run resumes.
- **Every solution goes through `check_feasible` before it is written** (P9). An infeasible one is written with `status = "INFEASIBLE"` and reported loudly.
- `code_version` = `git rev-parse --short HEAD`. Run full scenarios only on a clean working tree, on one fixed machine, with nothing heavy running beside it. Record CPU, RAM, OS, Python and library versions.
- Time is measured with `time.perf_counter()` and reported as a median; peak memory with `tracemalloc` in a separate pass when it slows timing down. Run timing sequentially, or write down the number of processes.
- ABC convergence histories go to `results/history/{instance_id}_s{seed}.npy`, only for 2 or 3 representative instances.

## 3. Analysing

- Tables and figures come only from `experiments/analysis.ipynb` reading the final `results/results.csv`; nothing is typed by hand. Figures go to `reports/figures/`, tables to `reports/tables/`.
- Report ABC as best / mean / standard deviation / worst gap over 30 runs and the rate of reaching the optimum; never only the best run.
- "Better" needs a test: Wilcoxon signed-rank (paired by instance), Mann–Whitney for independent groups, Friedman then Wilcoxon with Holm for several configurations (`docs/08` section 8). Always write the test name, statistic and p-value.
- Never compare A\* node counts with ABC evaluation counts directly.
- When a result differs from what the pilot or the documents expected, write what was measured and explain it. Do not tune until it matches.

## 4. Files

- `data/instances/` and `results/` may be regenerated; the final `results/results.csv` used by the report is committed (`.gitignore` comment). Large intermediate files go to `local/`, never to a commit.
- Do not commit a notebook with huge outputs; clear outputs that are not figures of the report.

## 5. Before reporting a number

1. The row exists in `results/results.csv` with a `code_version` that is on `main`.
2. The notebook cell that produced it runs from a fresh kernel.
3. You state the scenario, the dataset, the number of instances and seeds behind it.
