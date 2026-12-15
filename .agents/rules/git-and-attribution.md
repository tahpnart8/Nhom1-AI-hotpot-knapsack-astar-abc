---
trigger: always_on
description: Git workflow and the ban on AI attribution; applies to every task
---

# Git, contributors and attribution

The full rulebook is `AGENTS.md`. These points are repeated here because they are the ones tools most often break.

- Only the 5 people in `workflow/memory/people.md` may appear as contributors. **Never** write a `Co-authored-by` trailer naming Claude, Gemini, Copilot, Codex or any other agent, a "Generated with" or "Made with" line, a robot emoji byline, or name an AI tool as author, in a commit message, pull request or issue. This applies to every member. The hooks and CI reject them.
- Never run `git config user.name` or `git config user.email`. Commits are authored by the human whose machine you are on.
- Branch from the latest `main` as `type/issue-slug`. One issue per pull request. Never push to `main`. Never force push to `main`. Never use `--no-verify`.
- Commit subject: `type(scope): summary`, type and scope in English, summary in Vietnamese or English, not starting with a capital, 100 bytes at most, no period. Types: feat fix docs refactor test chore build ci.
- **Issues and pull requests are written in Vietnamese** (title and body). The keywords `Closes`, `Refs`, `Removal-Issue` and `Deviation` and the `type(scope):` prefix stay English.
- Nothing under `local/` is ever committed. Do not delete or rename existing feature code unless a `type:removal` issue says so.
- Say exactly what you ran and what it returned. Do not say something works if you did not run it.
