---
name: hotpot-record-decision
description: Append a durable decision to workflow/memory/decisions.md in the required shape. Use after choosing a formula detail, a bound speed-up, a data generator rule, a default, a library or a workflow rule, or when a missing decision was settled by picking a reasonable option.
---

`workflow/memory/decisions.md` is append only. You add to the end; you never change what is already there.

## Steps

1. **Decide it is a decision.** Routine implementation is not one. Log a choice between real alternatives that others must respect later (for example "prefix bound arrays per layer instead of scanning all steps", "weak/strong score formulas for D3", "PuLP rather than OR-Tools").
2. **Read the last three entries** of `workflow/memory/decisions.md` and the table in `docs/10-quyet-dinh-hoi-dap-nguon.md` section 1, so you do not contradict or duplicate one. If you are replacing an earlier decision, note its title.
3. **Write the entry** from `workflow/memory/decision-template.md`. Title: `## YYYY-MM-DD - <title>` with the real absolute date. Fill Decision, Context, Alternatives rejected (at least one, with the reason), Impact, Owner. English. No secrets, no emoji.
4. **Append only.** Add it at the end of the file. If it supersedes an earlier entry, that entry gets a `### Status` section added at its end, naming the new entry; nothing else in it changes. Check with `git diff --numstat workflow/memory/decisions.md`: the deleted count must be 0.
5. **Say it was recorded**, with the title, in your report. Only the leader edits `workflow/`; a member who needs a decision recorded proposes the entry in the issue or the pull request instead.

## Not allowed

Editing, reordering or deleting an existing entry. Pasting a token, key or personal data.
