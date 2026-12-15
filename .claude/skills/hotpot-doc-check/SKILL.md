---
name: hotpot-doc-check
description: Find where the design documents (docs/), the JavaScript reference and the Python code of the hotpot knapsack project disagree. Use before a pull request that changes behaviour, before the experiments start, or when asked whether the docs are up to date.
---

Documents are part of the code. This skill compares them and reports; it does not decide which side is right.

## Steps

1. **Signatures.** For every function and data class in `docs/05-kien-truc-code.md` sections 3 and 4, find it in `hotpot/` or `experiments/`: same module, same name, same parameters and defaults, same result dict keys. List public functions in the code that the document does not have.
2. **Model.** Compare `hotpot/model.py` with `docs/01-mo-hinh-toan.md` sections 3 to 5 line by line (money, grams, utility, ceiling S_d, preprocessing, `step_c`, `step_g`). Check that `tests/test_model.py` covers the Ba chỉ bò table and the counts of section 9.
3. **Algorithms.** A\* against `docs/02` (order of dishes, bound, loop, statuses, limits); ABC against `docs/03` (formula (2.2), repair, onlooker probability, scout rule, defaults); solver against `docs/04` section 1 (three outcomes, messages); and each against the matching JavaScript function of `reference/demo_chot_mon_lau.html`.
4. **Experiments.** `experiments/` against `docs/06` section 3 (generator, file names, seeds), `docs/08` sections 5 to 9 (scenarios, limits, the columns of `results.csv`) and `experiments/configs/scenarios.yaml`.
5. **App.** `app.py` and `app_ui/` against `docs/07` (blocks, order, state keys, messages, number format).
6. **Report outline.** `docs/00-tong-quan.md` section 6 against the teacher's four-chapter outline in `workflow/plan/barem.md`.
7. **Report** three lists: documented but missing in code, in code but missing in documents, and present in both but different (quote both sides with file and line). Say which searches you ran. If a source you needed does not exist yet (a body still raises `NotImplementedError`), say so instead of assuming.

## Not allowed

Editing a document so that it matches code you cannot justify (AGENTS.md R7). If code and document disagree, report it and let the leader decide.
