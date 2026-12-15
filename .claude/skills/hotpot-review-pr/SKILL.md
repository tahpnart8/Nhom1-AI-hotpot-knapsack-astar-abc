---
name: hotpot-review-pr
description: Leader or code owner (Hai Long for hotpot/, experiments/, app, tests, docs). Review a pull request of the hotpot knapsack project against its issue by testing the merged tree, and report a recommendation. Use when the leader asks to review, check or judge a pull request. Does not approve or merge unless told.
---

The reviewer is the leader, or Hai Long for pull requests whose files he co-owns under `.github/CODEOWNERS`. The question a review answers: **if this merges right now, is `main` still correct?** The diff alone does not answer it.

## First, which of the two paths

Run `gh pr diff N --name-only`. When no path ends in `.py` and none is under `tests/`, `data/` or a dependency file, this is a documents pull request: **skip steps 2, 3 and 6**. Judge the document against the issue's acceptance criteria, check the fence, the contributors and the language, and report.

## Steps

1. **Read.** `gh pr view N --json title,body,author,headRefName,baseRefName,files,statusCheckRollup` and the linked issue (`gh issue view <closed issue>`). Note the acceptance criteria and the scope fence.
2. **Get the merged tree.** Remember the current branch. `git fetch origin pull/N/head:pr-N`, `git switch pr-N`, `git rebase origin/main` (on the local throwaway branch only). If it conflicts, that is a finding; `git rebase --abort` and report.
3. **Test the merged tree.** `ruff check .` and `pytest -q`. Report the exact output.
4. **Check each acceptance criterion** one by one against the code and the test output, not against the pull request description. Mark each met, not met, or cannot verify here.
5. **Check faithfulness to the model and the reference.** Formulas against `docs/01`; the ported logic against the JavaScript function in `reference/demo_chot_mon_lau.html`; the A\* bound still admissible and unchanged in value (P3); ABC formula (2.2) and fitness = total score (P4); no `abc.py` (P5); money `int` (P6); seeds (P7); defaults unchanged (P8); `check_feasible` used (P9); algorithms only in `hotpot/`, no `streamlit` import there (P2); no library doing the search for us ("cài đặt lại từ đầu").
6. **Look for lost work.** `git diff --diff-filter=DR --name-status origin/main...pr-N`. Also scan the diff for large removed blocks. Any removal without an approved `type:removal` issue and `Removal-Issue: #N` is a blocking finding (R4).
7. **Check the fence and the rules.** Files outside the issue's list (R18); another module's file edited (R19, `workflow/plan/so-huu.md`); a public name or signature not in `docs/05` (R16); out-of-scope features (R17); new dependencies (R5); files from `local/` (R12); secrets (R11); documents not updated (R7).
8. **Check the style.** Read the diff for what `ruff` cannot judge (skill `hotpot-code`): names, function length, comments that restate the code, knowledge that belongs in `workflow/memory/code/`. Style findings are `minor`, unless the same pattern is everywhere, which is `major`.
9. **Check contributors.** Commits authored only by team members (`.github/team.txt`), **no `Co-authored-by` naming any agent, no AI byline** (R8). Any one of these is `blocking`.
10. **Return to the original branch** and delete the local `pr-N` branch.
11. **Report, in Vietnamese,** in this order: recommendation, then findings with file and line, each labelled `blocking`, `major`, `minor` or `question`, then the exact commands you ran and their results, then what you could not check. A pull request title or body not in Vietnamese is a `major` finding (R14). Any comment you draft for the pull request is Vietnamese, without the name of any AI tool.

## Recommendation values

`READY`, `CHANGES NEEDED`, or `BLOCKED`. This is a recommendation. **You never approve or merge on your own initiative.** When the leader, or Hai Long for code he reviewed as code owner, tells you to merge, run `gh pr merge N --rebase` (never `--delete-branch`); they decided and you are the hands.

## Read only

Do not edit the pull request's files to make it pass. A reviewer who patches quietly destroys the value of the review.
