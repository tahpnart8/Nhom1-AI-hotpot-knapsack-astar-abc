# Naming

The single authority for how branches, commits, pull requests, issues and labels are named. `workflow/scripts/lib/policy.sh` enforces the grammar of branches and commit subjects; keep the two in step.

## Branches

```text
<type>/<issue number>-<slug>
```

`type` is one of `feat fix docs refactor test chore build ci`. The slug is 2 to 6 lowercase words joined by `-`, describing the work rather than the files. There is no person's name in a branch; the pull request shows who wrote it.

```text
feat/12-astar-prefix-bound
fix/31-repair-over-budget
chore/1-bootstrap-repo
```

Branch from the latest `main`. One issue, one branch, one pull request. The only other accepted shape is `revert-<n>-...`, which GitHub creates when someone presses Revert on a merged pull request.

## Commit subjects

```text
<type>(<scope>): <imperative summary>
```

The `type` and `scope` stay English. The summary may be English or Vietnamese (a pull request title must be Vietnamese, see below). It does not start with a capital letter, has no trailing period, and the whole subject is at most 100 bytes: about 72 English characters or 55 Vietnamese ones. The scope is optional and names an area: `model`, `data`, `astar`, `abc`, `greedy`, `solver`, `reference`, `experiments`, `app`, `report`, `docs`, `plan`, `build`, `repo`. The type list is closed.

```text
feat(astar): thêm cận trên theo tiền và theo gam
fix(abc): sửa repair khi món đã ghim vượt ngân sách
```

| Type | Use for |
| --- | --- |
| `feat` | New behaviour (an algorithm, an app block, an experiment script) |
| `fix` | Behaviour that was wrong |
| `docs` | Documents only |
| `refactor` | Structure changes, behaviour does not |
| `test` | Tests only |
| `chore` | Housekeeping, dependencies, repository mechanics |
| `build` | Packaging and dependencies |
| `ci` | Workflow files |

The body, when there is one, says why. **It never contains a `Co-authored-by` line naming an AI tool or agent (Claude, Gemini, Copilot, Codex, ...) or any AI byline.** This holds for every member; the hooks and CI reject it.

## Pull requests

- **The title and the body are written in Vietnamese**, because people read them. The `type(scope):` prefix stays English. The title has the same shape as a commit subject and is checked as a commit subject. Every commit of the branch also lands on `main` (rebase and merge), so each commit subject must follow this grammar too. CI checks that the title and the body contain Vietnamese accented letters.
- The body follows a template and contains `Closes #N` (repeat the keyword before every number: `Closes #1, closes #2`), or `Closes: none`. A pull request that changes code uses `.github/PULL_REQUEST_TEMPLATE.md`. One that changes only documents uses the short `.github/PULL_REQUEST_TEMPLATE/tai-lieu.md`.
- A pull request that deletes or renames a file under `hotpot/`, `experiments/`, `app_ui/` or `app.py` also contains `Removal-Issue: #N`.
- These keywords stay English because tools read them: `Closes`, `Refs`, `Removal-Issue`, `Deviation`. Code names, file paths, commands and error messages are quoted as they are.
- A pull request GitHub generates itself (`Revert ...`, `Merge ...`) is exempt. A merge commit inside a branch is rejected by CI, because rebase and merge cannot take it (see the `hotpot-sync-branch` skill).

## Issues

**Written in Vietnamese**, title and body, using a form: `feature`, `bug`, `chore`, or `removal` (leader only). The title is an imperative sentence, no prefix and no identifier: `Cài đặt A* có cận trên min hai tài nguyên`. A code issue also carries the plan item (`Plan item: P3-B1`, a code from `workflow/plan/README.md`) and one `module:` label. The title has no code; the body does.

## Labels

`type:feature type:bug type:chore type:docs type:removal`, `area:model area:data area:astar area:abc area:solver area:experiments area:app area:report area:docs area:build area:repo`, `module:a module:b module:c module:d module:e` (the owner module of the files, `workflow/plan/so-huu.md`), `priority:p0 p1 p2`, `needs-leader-decision`, `blocked`. Created by `workflow/scripts/create-labels.sh`.

## Code

Package layout: `docs/05-kien-truc-code.md` section 1. Identifiers in English without accents; comments and docstrings in short Vietnamese; strings shown in the app in Vietnamese with accents. Never name a file `abc.py` (it hides the standard `abc` module): the ABC lives in `hotpot/abc_colony.py`.
