# AGENTS.md

The single rulebook for every AI tool working in this repository (Claude Code, Antigravity, Codex, any other).
`CLAUDE.md` imports this file; there is deliberately no `GEMINI.md`, so no second copy can disagree.
People are not bound by this file; it exists because a tool can change many files fast and can report work it did not do.

## 1. The project

Final project of the **Artificial Intelligence** course (UEH, Nhom 1, five students). Topic: *Applying A\* and Artificial Bee Colony (ABC) to the knapsack problem*, with a **Streamlit demo app** for a real problem.

The real problem is **"Chốt món lẩu nhóm"**: a table of 4 to 20 people orders hot pot dishes à la carte. Each person votes on dishes (0 / Thích = 1 / Rất thích = 2). The app decides **how many portions of each dish to order (0; 0,5; 1; 1,5; 2 ...)** to maximise the total liking score, under two constraints: total money (including the pot) ≤ budget, and total grams ≤ the table's appetite.

Classification: **bounded multidimensional knapsack (2 constraints) with concave, diminishing returns**. Each dish is **one integer variable** s_d = number of half portions.

The teacher's grading scheme is `workflow/plan/barem.md`. It grades code organisation, algorithms **implemented from scratch**, experiments, the GUI, **the task distribution of the team**, the report chapters, the presentation and the Q&A.

## 2. Stack (facts, not wishes)

- Python ≥ 3.10 (CI uses 3.11). Libraries in `requirements.txt` only: `streamlit`, `numpy`, `pandas`, `pulp`, `scipy`, `matplotlib`, `pyyaml`, `pytest`. Lint with `ruff` (configured in `pyproject.toml`).
- Algorithms are written from scratch with the standard library and numpy (`heapq`, `random`, `bisect`). PuLP is only the **reference solver** that computes OPT for tests and experiments; it is never the algorithm being evaluated.
- Layout: `docs/05-kien-truc-code.md` section 1. Algorithms in `hotpot/`, experiments in `experiments/`, the app in `app.py` and `app_ui/`.

## 3. Read this at the start of a session

1. `workflow/memory/people.md`, `workflow/memory/preferences.md`, and the last entries of `workflow/memory/decisions.md`.
2. The issue you are working on, its plan item (a code such as `P3-B1` in `workflow/plan/README.md`), and `workflow/plan/so-huu.md` for which files your module owns.
3. The design document for the work, and only the sections you need:

| When you work on | Read |
| --- | --- |
| Context, scope, report outline, what is out of scope | `docs/00-tong-quan.md` |
| `model.py`, any money, gram or score formula | `docs/01-mo-hinh-toan.md` (**source of truth of the model**) |
| A\* | `docs/02-thuat-toan-astar.md` |
| ABC | `docs/03-thuat-toan-abc.md` |
| Solve modes, L/U certificate, PuLP reference, greedy | `docs/04-solver-auto-reference.md` |
| Package layout, function signatures, data classes, tests | `docs/05-kien-truc-code.md` |
| Demo menu, sample tables, experiment data generator | `docs/06-du-lieu.md` |
| Streamlit app | `docs/07-app-streamlit.md` |
| Experiments (chapter of Phat) | `docs/08-thuc-nghiem-chuong4.md` |
| Phases and done criteria | `docs/09-lo-trinh.md` |
| Why the design is as it is, defence questions, references | `docs/10-quyet-dinh-hoi-dap-nguon.md` |
| What the teacher's slides and books say (A\*, ABC pages, libraries, code style) | `docs/11-tai-lieu-mon-hoc.md` |

4. The verified reference code: `reference/demo_chot_mon_lau.html` (A\*, ABC and the model in JavaScript). When porting to Python, **follow the logic of this file**. Expected results: `tests/fixtures/expected_demo.json`.
5. Before you write Python: the `hotpot-code` skill, and `workflow/memory/code/` for the area you are about to touch.

## 4. Where things are

| Path | Holds |
| --- | --- |
| `hotpot/` | The algorithm package: data, model, A\*, ABC, greedy, solver, PuLP reference |
| `experiments/` | Dataset generator, OPT, scenario runner, analysis notebook |
| `app.py`, `app_ui/` | Streamlit app; one file per screen block |
| `tests/` | pytest; `tests/fixtures/expected_demo.json` holds the verified numbers |
| `data/`, `results/`, `reports/` | Input data, raw experiment results, figures and tables for the report |
| `docs/` | Design documents, Vietnamese. What the system is |
| `reference/` | Verified JavaScript demo and the experiment walkthrough page. Read only |
| `workflow/plan/` | Delivery plan, plan codes, ownership (`so-huu.md`), grading scheme (`barem.md`). Only the leader edits it |
| `workflow/guide/` | Advice for people using AI on this repository. Vietnamese. Not a rulebook |
| `workflow/memory/` | Why it is that way: decisions (append only), preferences, people; `code/` holds lessons about the code |
| `.agents/` | Source of rules, workflows and skills for Antigravity and Codex |
| `.claude/` | Claude Code settings, sub-agents and the mirror of the skills |
| `.github/`, `.githooks/`, `workflow/scripts/` | Templates, naming rules, CI, code owners, team list, local guards and helper scripts |
| `local/` | Each person's private scratch folder. Ignored by git, blocked by the pre-commit hook. Never commit from it, never reference it from tracked files |

## 5. Commands

```
python -m venv .venv && .venv\Scripts\activate          # macOS, Linux: source .venv/bin/activate
pip install -r requirements.txt ruff
ruff check .
pytest -q
streamlit run app.py
python -m experiments.make_datasets                     # D1 to D3 into data/instances/
python -m experiments.compute_opt                       # OPT with PuLP into data/opt.csv
python -m experiments.run --scenario KB1 --pilot
sh workflow/scripts/setup-dev.sh                        # once per clone; Windows: workflow/scripts/setup-dev.ps1
sh workflow/scripts/tests/policy-test.sh                # after touching workflow/scripts/ or .githooks/
```

## 6. Project invariants (never change on your own)

**P1. One model** shared by the algorithms, the experiments and the app (`docs/01`):
- Money(s) = ⌊s/2⌋·price + (s odd ? half_price : 0). A dish without half portions costs s·price.
- Grams(s) = q·g, with q = s/2 when the dish has half portions, otherwise q = s.
- Score(s) = V_d·u(q), with V_d = total votes × 10.
- u(q): the k-th whole plate earns r^(k−1); a half plate earns half the value of the plate in progress. Default r = 0,6.
- Half price = round(0,55·price / 1000)·1000.
- Appetite: ít 300 / vừa 450 / nhiều 600 g.

**P2. Algorithms live in the `hotpot/` package.** The app and the experiments only `import`; never rewrite an algorithm elsewhere. `hotpot/` never imports `streamlit`.

**P3. A\* keeps an admissible heuristic**: UB = min(gram bound, money bound with the cheapest step). Every speed-up must return exactly the same bound value.

**P4. ABC uses formula (2.2)** v = s + φ(s − s_k), then rounds and clips. Every solution is repaired to be feasible. Fitness = total score (never 1/(1+f)).

**P5. Never create a file named `abc.py`**: it hides the standard `abc` module. Use `abc_colony.py`.

**P6. Money is an integer number of đồng (`int`).** Constraint comparisons use a tolerance of `1e-9`.

**P7. Everything random has a seed.** Experiments must be reproducible.

**P8. Default parameters are frozen** (ABC SN = 20, limit = 40, MCN = 150; r = 0,6) once KB1 to KB3 have started. Changing one means re-running everything.

**P9. Every solution passes the independent `check_feasible()`** before it is recorded.

**P10. No restaurant brand** (for example Haidilao) in the app name or the interface. The demo menu is illustrative.

**P11. In the report, the ABC then A\* mode is called "thiết kế của nhóm"**; never claim it is a new method.

**P12. Test anchors**: the sample 4-person table must score **295** and the 10-person table **1.089** (r = 0,6). Tests compare values, not dish lists (ties are possible).

## 7. Working rules

**R1. Say what you actually ran.** Give the exact command and its real result. A check that failed, was skipped or could not run here is reported as such. Never call untested code working.

**R2. Evidence, or say it is unverified.** Do not invent an API, function or parameter of Streamlit, PuLP, numpy or scipy. Check the official documentation or the installed package. If you cannot verify something, write "unverified" and say what would verify it.

**R3. Stay inside the issue.** Change only what the issue asks, inside the files it allows. No drive-by refactor, no formatting churn, no renamed identifiers. Report dead code you notice; do not delete it.

**R4. Never delete or rename existing feature code.** Removing or renaming a file under `hotpot/`, `experiments/`, `app_ui/` or `app.py` needs an issue labelled `type:removal` opened by the leader, and the pull request must contain the line `Removal-Issue: #N`. CI fails such a deletion or rename without it, and flags a file there that loses more than 40 lines. When resolving a merge conflict, keep both sides; use the `hotpot-sync-branch` skill.

**R5. No new dependency without an issue.** Add nothing to `requirements.txt` or `pyproject.toml` unless the issue is a `chore(deps)` or `build` issue that names it. CI fails a pull request that changes those files unless its title starts with `build(` or `chore(`.

**R6. Ask first, in three cases.** (a) Changing a formula, a default parameter, a signature of `docs/05` section 4, or a data schema of `docs/06`. (b) Adding or changing a dependency. (c) Removing or renaming a feature. If `docs/` and the reference code disagree, **stop and ask**; do not pick one. Implementation details (private helpers, local names, loop order) are not a stop: choose the reasonable option, record a durable one with the `hotpot-record-decision` skill, and continue.

**R7. Documents change with the code.** A pull request that changes behaviour described in `docs/` updates that document in the same pull request (for example the bound speed-up chosen for A\* goes into `docs/02` section 5). Do not edit a document to make it match code you could not get right; if code and document disagree, say so.

**R8. No AI attribution, ever.** Only the 5 collaborators may appear as contributors. Never add a `Co-authored-by` trailer naming Claude or any other agent or AI tool, a "Generated with" or "Made with" line, a robot emoji byline, or any mention of an AI tool as author, in a commit message, pull request title or body, issue, or comment. This applies to every member's machine. Commits are authored by the human whose machine you are on. Never run `git config user.name` or `user.email`. The hooks, CI and the repository rules reject all of the above; do not look for a way around them.

**R9. Git discipline.** Branch from the latest `main` as `type/issue-slug` (for example `feat/12-astar-port`). One issue per pull request. Commit subjects are `type(scope): imperative summary`. Never push to `main`, never force push to `main`, never use `--no-verify`. Every pull request is merged with **rebase and merge**, so every commit of your branch stays on `main` under your name: commit in small steps that each pass `pytest`, each with a real subject. **Never merge `main` into your work branch**; to catch up, follow the `hotpot-sync-branch` skill (rebase, then `git push --force-with-lease` on your own branch only). The full grammar is `.github/NAMING.md`.

**R10. You do not decide that work is done.** No AI step approves, merges or marks its own work verified. A passing test run is not a decision. When the leader, or Hai Long for code he reviewed as code owner (`.github/CODEOWNERS`), asks you to merge a specific pull request, do it (`gh pr merge --rebase`, never `--delete-branch`); they decided and you are the hands.

**R11. No secrets.** Never commit keys, tokens, passwords or `.env` files.

**R12. Nothing from `local/` is ever committed.** Do not move a file out of `local/` into the tracked tree unless the person asks and the issue lists it.

**R13. Smallest change that does the job, with a test.** Reuse what exists before writing new code. Every algorithm or formula change leaves the smallest pytest that fails if it breaks; anchor numbers come from `tests/fixtures/expected_demo.json` and `docs/`.

**R14. Issues and pull requests are written in Vietnamese.** Title and body, because people read them. Fill the issue forms and the pull request template as they are. Keep in English: the `type(scope):` prefix of a title, the keywords `Closes`, `Refs`, `Removal-Issue` and `Deviation`, and anything quoted verbatim (code names, paths, commands, error messages). CI rejects a pull request whose title or body has no Vietnamese in it.

**R15. Write plain, readable Python.** Follow the `hotpot-code` skill for every line you write or change. What you learn about the code or a library that the code cannot say goes in `workflow/memory/code/`, not in long comments.

**R16. Names and signatures come from the specification.** Every public function, class, field, parameter and dict key of a result (`levels`, `value`, `status`, `time_s`, ...) must exist, spelled exactly, in `docs/05-kien-truc-code.md`, `docs/02` to `docs/04`, `docs/06` or `docs/08`. Phase 0 already created every public function with its signature; you fill bodies. If a name you need is not there, stop and ask in the issue; do not invent it.

**R17. Out of scope is never built.** The list "Ngoài phạm vi" in `docs/00-tong-quan.md` section 7 (≥ constraints, paired dishes, combos, uneven bill split, user accounts, ordering machine link, enforced fairness) gets no code, no stub, no UI.

**R18. Touch only the files the issue lists.** The issue's list of files to create or change is the scope fence. A file that is not listed is out of scope even for a one-line fix; report it in the issue instead.

**R19. Files have owners.** `workflow/plan/so-huu.md` says who owns which file. Do not edit another module's file, even to fix it; say so in the issue. Shared files (`docs/`, data fixtures, dependency files, rule files) are leader only.

**R20. Stop on a gap.** If the issue, its plan item, `docs/` and the reference code disagree, or the issue asks for something outside its scope, do not choose silently. Comment on the issue in Vietnamese with the two readings and wait.

## 8. Code conventions (short form)

- Identifiers in English without accents; comments and docstrings in short Vietnamese; strings shown in the app in Vietnamese with accents. Numbers in the app use the Vietnamese format: `1.089`, `2,5`, `2.988.000 đ`.
- No global mutable state. The app keeps state in `st.session_state`. Algorithms take a `Problem` and return a `dict` with at least `levels, value, status, time_s`.
- Measure time with `time.perf_counter()`; measure peak memory with `tracemalloc` only in the experiment layer.
- Do not add features outside the scope of `docs/00-tong-quan.md`.

## 9. Workflow and skills

Issue, then branch, then pull request, then the leader or the code owner reviews and rebase merges. The skills below carry out each step the same way for everyone; their source is `.agents/skills/`.

**A pull request that changes no Python file takes the short path**: the four heading template `.github/PULL_REQUEST_TEMPLATE/tai-lieu.md`, no pytest run, and the reviewer judges the document against the issue. `Closes #N`, Vietnamese title and body (R14), the branch and commit grammar (R9) and no AI attribution (R8) still hold.

| Skill | Use it to |
| --- | --- |
| `hotpot-new-issue` | Turn an idea into a correctly formed issue |
| `hotpot-start-task` | Begin an issue: read it, create the branch, state the scope fence |
| `hotpot-code` | Write Python the project way: plain, tested, faithful to the model and the reference code |
| `hotpot-streamlit` | Build an app block so all nine look like one app |
| `hotpot-experiment` | Run or change an experiment so the results stay reproducible |
| `hotpot-sync-branch` | Rebase your branch onto the latest `main` without dropping anyone's code |
| `hotpot-open-pr` | Verify, then open the pull request from the template |
| `hotpot-review-pr` | Leader or code owner: judge a pull request against its issue on the merged tree |
| `hotpot-record-decision` | Append a decision to `workflow/memory/decisions.md` |
| `hotpot-doc-check` | Find where `docs/` and the code disagree |
| `hotpot-guide` | Point the person to the right page of `workflow/guide/` when they are stuck or something was refused |

**The guide is advice, not law.** `workflow/guide/` teaches people how to direct you well. Only the rules in sections 6 and 7 bind you. When a person is stuck, or a hook, a CI check or a rule refuses something, use `hotpot-guide` to point them to the right page in one or two lines. If they choose to skip a step of the guide, say once what it costs and let them. The exceptions are the things tooling rejects anyway (R8, R9, R11, R12 and the naming, removal and dependency checks): those you never help bypass.

## 10. Language

Talk to people in the language they use (the team writes Vietnamese).

| Written in | What |
| --- | --- |
| Vietnamese | **Issues and pull requests** (title and body, R14), `docs/`, `workflow/guide/`, `workflow/plan/`, `README.md`, code comments and docstrings, strings in the app, comments you post for a person to read, and every message to the person you work with |
| English | Files for AI tools (`AGENTS.md`, `.agents/`, `.claude/`), `workflow/memory/`, code identifiers, and the `type(scope):` prefix of a title |
| Either | Commit messages |

Do not use emoji in any written artifact.
