---
name: hotpot-code
description: How to write Python for the hotpot knapsack project so a classmate can read it and the teacher sees the algorithm implemented from scratch; faithful to docs/01 and the JavaScript reference, tested against 295 and 1.089, short Vietnamese comments, lasting knowledge in workflow/memory/code/. Use whenever you write or change Python, before you write it and again before you finish.
---

Write the code a classmate who followed the course can read on the first pass, and that the teacher can grade as "thuật toán trình bày rõ ràng, cài đặt lại từ đầu". Plain Python, one idea per line, names that say what they mean.

These rules apply to **the lines you write or change**. Do not rewrite existing code for style (AGENTS.md R3).

## Faithful first

- **The model is `docs/01-mo-hinh-toan.md`.** Every money, gram and score formula is copied from it, never re-derived. Money is `int`; compare constraints with the tolerance `1e-9` (AGENTS.md P1, P6).
- **The logic is `reference/demo_chot_mon_lau.html`.** Open the JavaScript function you are porting (`buildProblem`, `astar`, `abc`, `repair`, `solve`) and follow it step by step: same order of loops, same tie-breaks, same stopping rules. Allowed differences are listed in `reference/README.md` (random generator, small node-count differences). If the document and the JavaScript disagree, stop and ask (R6).
- **Signatures are frozen.** Phase 0 created every public function of `docs/05-kien-truc-code.md` section 4. Fill the body; do not rename, reorder or add parameters, and return the agreed dict keys (`levels`, `value`, `status`, `time_s`, and the per-algorithm keys) (R16).
- **From scratch.** A\*, ABC, repair and greedy use only the standard library and numpy (`heapq`, `bisect`, `random`, `time`). No optimisation or search library. PuLP appears only in `hotpot/reference.py`.
- **Algorithms never import `streamlit`** and never print. They return data; the app and the experiments decide how to show it (P2).

## Readable

- **Small functions that do one thing.** About 40 lines at most, at most three levels of nesting, early `return` instead of deep `else`. A hot loop in A\* may be longer when splitting it would slow it down: say so in one comment line.
- **Type hints on every public function**, as in the skeleton. Local variables need none.
- **Names are whole words in English**, except the symbols of the documents (`P`, `D`, `V`, `T`, `c`, `g`, `v`, `SN`, `MCN`, `r`, `s`, `t`), which keep their document spelling so the code reads like the formulas.
- **Comprehensions are fine when they fit on one line and do one thing.** Nested comprehensions, `lambda` chains, `functools.reduce` and clever one-liners are not.
- **No magic numbers.** Defaults and limits come from the documents and live as named constants or default arguments (for example `SN: int = 20`).
- **No global mutable state.** Randomness comes from a `random.Random(seed)` or `numpy.random.default_rng(seed)` created inside the function (P7).
- **Errors are explicit.** Raise `ValueError` with a Vietnamese message for bad input; never an empty `except`.

## Comments

- In **Vietnamese**, at most one or two lines, and only for **why**: the formula number of the document (`# công thức (2.2), docs/03 mục 3`), a trap, a rule you must not break. Never restate the code.
- A one-line docstring on each public function saying what it returns, pointing to the document section.
- No commented-out code, no `TODO` without an issue number, no author or date comments, no decorative banners.

## Tests

- **Write the test with the code** (R13). Anchor values come from `tests/fixtures/expected_demo.json` and `docs/`: the 4-person table scores 295, the 10-person table 1.089 (r = 0,6). Compare values with `pytest.approx(..., abs=1e-6)`, not dish lists.
- Every solver test also checks `check_feasible`.
- A random algorithm gets a reproducibility test: the same seed gives the same result.
- Keep each test fast (under a few seconds). Large instances belong to the experiments, not to pytest.

## Where knowledge goes

**Not in the code.** When you learn something a future reader needs and the code cannot say (a difference between the port and the JavaScript, a PuLP status trap, a bound speed-up that failed), write it in `workflow/memory/code/<area>.md` (rules in `workflow/memory/code/README.md`). Choices between real alternatives go to `workflow/memory/decisions.md` with the `hotpot-record-decision` skill.

## Example

Not this:

```python
ub = min(sum(x for x in sorted([s.dv for s in st if s.k >= k], key=lambda d: -d)[:n]), cb)
```

This:

```python
def greedy_bound(steps: list[Step], k: int, cap: float) -> float:
    """Cận Fractional theo một tài nguyên, chỉ lấy bước của món ở tầng >= k (docs/02 mục 2)."""
    total = 0.0
    for step in steps:
        if step.k < k:
            continue
        if step.w <= cap:
            cap -= step.w
            total += step.dv
        else:
            total += step.dv * cap / step.w
            break
    return total
```

## Before you finish

1. `ruff check .` and `pytest -q`. Report the exact output (R1).
2. Re-read your diff against the JavaScript function and the document section once more.
3. List every public name you used with the document line that defines it; anything without a line is reported as "not in the specification" (R16).
4. Write any lasting knowledge into `workflow/memory/code/` and tell the person you did.
