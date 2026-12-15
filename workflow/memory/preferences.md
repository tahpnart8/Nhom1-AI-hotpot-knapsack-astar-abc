# Preferences

Standing instructions from the team leader (`tahpnart8`) that outlive a single task. Decisions about the system go in `decisions.md`, not here.

## How the team works

- **The leader does the research and development, then splits the work into GitHub issues**, one module per person, as evenly as possible. Members code and contribute through pull requests; the leader (or Hai Long for code and documents he co-owns) reviews and merges. Nobody merges their own pull request.
- **Everyone works the same way**: issue, branch, pull request, review, rebase merge (every commit is kept). No personal variations of naming, templates or flow. The skills in `.agents/skills/` (mirrored in `.claude/skills/`) carry out each step identically for everyone.
- **Most code is written with AI tools** (Claude Code, Antigravity, Codex). The repository must give any AI enough context to avoid inventing things, breaking working code, or editing another member's files.
- **Each member has a personal scratch folder `local/`** at the repository root. It is ignored by git and blocked by the pre-commit hook; drafts and experiments go there, never in a commit.

## Contributors

- **Only the five people in `people.md` may be contributors.** A commit never carries a co-author line naming the agent that helped (no `Co-authored-by: Claude ...`, Gemini, Copilot, Codex or any other), no "Generated with" footer, no bot account. This applies to every member (leader instruction, 2026-12-15). Enforced by hooks, CI and repository rules.

## Grading

- The teacher's grading scheme is in `workflow/plan/barem.md`. Work that serves no column there is questioned before it starts.

## Communication

- Talk to the leader in Vietnamese.
- **Issues and pull requests (title and body) are in Vietnamese**, because people read them. Files for AI tools and `workflow/memory/` are in English; commit messages may be either. `docs/`, `workflow/guide/`, `workflow/plan/` and `README.md` are in Vietnamese. Code identifiers are English without accents; code comments and docstrings are short Vietnamese.
- No emoji in any written artifact.

## Reporting

- Report the exact command run and its real result. A check that failed, was skipped or could not run is reported as such.
- Never describe untested work as working. Green CI is a claim to check on the merged tree, not a conclusion.
