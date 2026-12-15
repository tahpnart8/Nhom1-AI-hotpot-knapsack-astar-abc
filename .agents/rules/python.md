---
trigger: glob
globs: "**/*.py"
description: Python conventions for the hotpot knapsack project
---

# Python code in this project

Detail: the `hotpot-code` skill. Layout and signatures: `docs/05-kien-truc-code.md`.

- Formulas come only from `docs/01-mo-hinh-toan.md`; ported logic follows `reference/demo_chot_mon_lau.html`. Test anchors: 295 (4 people) and 1.089 (10 people).
- Algorithms live in `hotpot/`, written from scratch with the standard library and numpy. PuLP only in `hotpot/reference.py`. `hotpot/` never imports `streamlit`.
- Fill the bodies of the functions phase 0 created; do not add public functions or change signatures without the leader.
- Never create `abc.py`. Money is `int`; tolerance `1e-9`. Every random choice has a seed.
- Identifiers in English; comments and docstrings in short Vietnamese (one or two lines, why not what).
- `ruff check .` and `pytest -q` before you finish; report the real output.
- Edit only files your issue lists and your module owns (`workflow/plan/so-huu.md`).
