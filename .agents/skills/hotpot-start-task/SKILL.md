---
name: hotpot-start-task
description: Begin work on an issue of the hotpot knapsack project; read it, claim it, create the correctly named branch from the latest main, and state the scope fence before any code. Use when told to work on, start, pick up or implement an issue number.
---

Prepare to implement issue `N`. This skill ends with a plan; writing code starts after it.

## Steps

1. **Read the issue.** `gh issue view N --json number,title,body,labels,assignees,state`. Stop if it is closed, is a `type:removal` issue you were not told to do, or is assigned to a different person than the one you are working for.
2. **Read what it names.** The plan item in `workflow/plan/README.md`; `workflow/plan/so-huu.md` for the module; the sections of `docs/` the issue lists; the JavaScript function in `reference/demo_chot_mon_lau.html` when porting; `workflow/memory/code/` for the area. Do not read more than you need.
   Check the issue is complete: module, plan item, names used, file list, dependencies, acceptance criteria. If one is missing, stop and say which (AGENTS.md R20).
3. **Check the module and the dependencies.** The module in the issue must own the files it lists (`so-huu.md`). Every plan item under "Phụ thuộc" must already be on `origin/main` (the function bodies there no longer raise `NotImplementedError`). If not, stop, do not write it yourself, and tell the person to label the issue `blocked`.
4. **Claim it.** If unassigned, `gh issue edit N --add-assignee @me`.
5. **Get a clean base.** `git status` must be clean; if not, stop and tell the user. Then `git fetch origin` and `git switch -c <type>/N-<slug> origin/main`. Type comes from the issue (`type:feature` gives `feat`, `type:bug` gives `fix`, `type:chore` gives `chore`, `build` or `docs`). The slug is 2 to 6 lowercase words.
6. **Install the guards once.** If `git config core.hooksPath` is not `.githooks`, tell the user to run `sh workflow/scripts/setup-dev.sh` (Windows: `workflow/scripts/setup-dev.ps1`).
7. **Check the environment.** `python -m pytest -q` runs on the fresh branch. If the virtual environment or a library is missing, tell the person the install command (`pip install -r requirements.txt ruff`); do not add a dependency.
8. **State the scope fence.** Copy it from the issue, verbatim: the files you may create or change, and the forbidden files. Do not widen it. Add what is out of scope, the existing code you must not delete or rename (R4), and the documents you will update (R7). If the work needs a file that is not listed, stop and comment on the issue (R18).
9. **Propose a short plan**: the steps, the files each step touches, the test that proves each step, and the anchor values (295, 1.089, PuLP agreement) you will check. List the names you will use with the document line that defines each (R16). Anything that needs an R6 question is asked now.
10. **Wait** for the requester's go-ahead if the plan involves a choice they did not make. Otherwise start, following the `hotpot-code` skill (and `hotpot-streamlit` or `hotpot-experiment` when relevant).

## Report

In Vietnamese: the branch name, the scope fence, the plan, and anything unverified. Never claim a check ran that did not. Any comment you post on the issue is in Vietnamese too.
