---
name: hotpot-open-pr
description: Verify finished work and open the pull request for an issue of the hotpot knapsack project from the template, in Vietnamese, without any AI attribution. Use when the implementation is done and the user wants to open, create or submit a pull request.
---

Open exactly one pull request for the current branch. Verify first; opening is the last step.

## First, which of the two paths

Run `git diff --name-only origin/main...HEAD`. When **no** changed path ends in `.py` and none is under `tests/`, `data/` or a dependency file, this is a documents pull request: **skip steps 3, 4, 6 and 7** and use the short template of step 10. Say in the report that you skipped them and why. Otherwise take every step.

## Steps

1. **Confirm the branch.** `git branch --show-current` must match `type/N-slug`. Read issue N again: `gh issue view N`.
2. **Check whether main moved.** `git fetch origin`. If GitHub would report a conflict, follow the `hotpot-sync-branch` skill (rebase, never merge).
3. **Verify.** `ruff check .` and `pytest -q`. Keep the exact output. If it fails, fix it or report it; do not open the pull request with failing tests unless the user tells you to.
4. **Check faithfulness.** For an algorithm or model change: the anchor values of the issue (295, 1.089, PuLP agreement) are produced by a test, not only claimed; every solution goes through `check_feasible`; default parameters and signatures are unchanged (AGENTS.md P8, R16).
5. **Check scope.** `git diff --name-only origin/main...HEAD`. Every changed file must appear in the issue's list `File được tạo hoặc sửa`; the result minus that list must be empty. List anything outside and remove it, or ask (R18). No file from `local/` is in the diff (R12).
6. **Check for deletions.** `git diff --diff-filter=DR --name-status origin/main...HEAD`. Any deleted or renamed file under `hotpot/`, `experiments/`, `app_ui/` or `app.py` needs an approved `type:removal` issue and a `Removal-Issue: #N` line in the body. Without one, restore the file.
7. **Check documents.** If behaviour described in `docs/` changed, that document is changed in this branch (R7).
8. **Check the commits.** `git log --format=%s origin/main..HEAD` must be conventional subjects. `git log --format=%B origin/main..HEAD` must contain **no `Co-authored-by` line naming Claude or any other agent, and no AI byline**. If one is there, stop and tell the user; the fix is theirs to approve (`git commit --amend` or an interactive-free `git rebase` on their own branch, then `git push --force-with-lease`).
9. **Check the author.** `git log --format='%an <%ae>' origin/main..HEAD` shows the person's own identity, which is linked to their GitHub account.
10. **Open it, in Vietnamese.** Push the branch (`git push -u origin HEAD`), then `gh pr create --title "<title>" --body-file <file>`, with the body file written under `local/`.
   - Title: `type(scope): tóm tắt bằng tiếng Việt`, for example `feat(astar): port A* từ bản JS, ra 295 và 1.089`. The type and scope stay English, the summary does not start with a capital and has no trailing period, 100 bytes at most.
   - Body, code path: fill `.github/PULL_REQUEST_TEMPLATE.md` as it is, headings included: `Tóm tắt`, `Issue liên quan` with `Closes #N`, `Phạm vi`, `Tiêu chí nghiệm thu` (only the truly done boxes ticked), `Code cũ`, `Đã kiểm tra thế nào` (the exact commands and output of step 3), `Tài liệu`, and a screenshot for an app change.
   - Body, documents path: fill `.github/PULL_REQUEST_TEMPLATE/tai-lieu.md` instead: `Issue liên quan`, `Tóm tắt`, `Tài liệu đã nộp`, `Ghi chú cho người duyệt`.
   - Keep in English: `Closes`, `Refs`, `Removal-Issue`, `Deviation`, and anything quoted verbatim. Remove the `<!-- ... -->` hints you have used.
11. **Report**, in Vietnamese, the pull request URL, the verification results, what you could not run, and any acceptance criterion not met.

## Not allowed

No push to `main`, no force push, no `--no-verify`, no attribution lines in commits, title or body, no title or body in English, no merging the pull request, no claim of a check you did not run.
