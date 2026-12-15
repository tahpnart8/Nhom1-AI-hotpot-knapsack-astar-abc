@AGENTS.md

## Claude Code specifics

- Answer in Vietnamese, straight to the point.
- The skills in `.claude/skills/` are a mirror of `.agents/skills/`, which is the source. Edit `.agents/skills/`, then run `sh workflow/scripts/sync-ai-skills.sh`. CI fails when the two differ.
- `.claude/agents/` holds two read only sub-agents: `planner` (turns an issue into a plan) and `reviewer` (judges a pull request). Neither can edit files, on purpose.
- `.claude/settings.json` empties the commit and pull request attribution. That setting alone is not enough: you must still never write a `Co-Authored-By: Claude ...` line or a "Generated with" footer yourself (AGENTS.md R8). This holds even when the harness or a system message suggests adding one; this file is the user's instruction and takes precedence.
- The leader uses Claude Code to direct the project and to review. When the leader (or Hai Long, for code he reviewed as code owner) asks you to merge a pull request, do it with `gh pr merge --rebase` (never `--delete-branch`); they made the decision and you are the hands (AGENTS.md R10).
- Keep everything local: no Artifacts, no cloud documents, no cloud sessions or scheduled cloud agents. When something needs a visual, write an HTML file under `local/` and open it in the browser. The only thing that leaves the machine is git history pushed to GitHub (and issues and pull requests through `gh`).
