# Decisions

Append only. Never edit, reorder or delete an entry; see `README.md` in this folder. Newest entries go at the end.

The design decisions made before the repository existed (problem choice, model, bounds, ABC encoding, solver, experiment method) are listed in `docs/10-quyet-dinh-hoi-dap-nguon.md` section 1. They are not repeated here.

## 2026-12-15 - Only the five team members are contributors

### Decision
No AI tool, bot or outside account may appear as author, co-author or contributor. No commit, pull request or issue carries a `Co-authored-by` line naming an agent (Claude, Gemini, Copilot, Codex or any other) or a "Generated with" footer. This applies to every member. Enforced by the `commit-msg` and `pre-push` hooks, the `policy` CI check, `.github/team.txt`, and the AI tool settings (`.claude/settings.json` empties the attribution).

### Context
The teacher grades the task distribution of the team, so the contributor list must show the five members and their own work. The previous team project (`tahpnart8/NHOM3-MobileApp`) used the same rule and the same enforcement.

### Alternatives rejected
| Alternative | Why not |
| --- | --- |
| Allow AI co-author trailers | Puts AI tools on the contributor list and blurs who did which part |
| Rely on people remembering | AI tools add the trailer by default; only a hook and CI catch it reliably |

### Impact
`AGENTS.md` R8, `.githooks/`, `workflow/scripts/lib/policy.sh`, `.github/workflows/policy.yml`, `.github/NAMING.md`.

### Owner
tahpnart8

## 2026-12-15 - Team workflow copied from the previous project

### Decision
The repository uses the workflow of `tahpnart8/NHOM3-MobileApp`, adapted to Python: one rulebook `AGENTS.md` imported by `CLAUDE.md`; skills in `.agents/skills/` mirrored to `.claude/skills/`; issue, branch `type/N-slug`, pull request in Vietnamese, rebase merge; module ownership in `workflow/plan/so-huu.md`; a personal ignored `local/` folder. The AI rule files are tracked so every member's tool follows the same rules.

### Context
Five people code with AI tools in parallel. The previous project showed that without one shared rule set, tools invent names, delete teammates' code and edit files outside their task.

### Alternatives rejected
| Alternative | Why not |
| --- | --- |
| Keep the AI rule files untracked, each member copies them | Copies drift; the previous project only untracked them at the very end |
| A lighter workflow without hooks and CI | The contributor rule and the naming grammar would not be enforced |

### Impact
Every folder under `workflow/`, `.agents/`, `.claude/`, `.github/`, `.githooks/`.

### Owner
tahpnart8

## 2026-12-15 - Python package layout and phase 0 skeleton

### Decision
The code follows `docs/05-kien-truc-code.md` section 1. Phase 0 creates every module of `hotpot/` and `experiments/` with the agreed signatures of section 4 and bodies that raise `NotImplementedError`, so members only fill bodies and never invent a signature. Lint is `ruff check .` with rules E, F, W, B; tests are `pytest -q`; CI runs both on Python 3.11.

### Context
Parallel work needs fixed interfaces from the first day: the experiments (module E) and the app (module D) call functions that modules A, B and C write.

### Alternatives rejected
| Alternative | Why not |
| --- | --- |
| Each owner creates their files when they start | Signatures drift and callers block on each other |
| Strict style rules (docstring on every function, type checker) | Cost more review time than they save in a short course project |

### Impact
`hotpot/`, `experiments/`, `app.py`, `app_ui/`, `pyproject.toml`, `.github/workflows/build.yml`.

### Owner
tahpnart8
