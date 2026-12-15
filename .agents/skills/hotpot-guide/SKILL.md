---
name: hotpot-guide
description: Point a contributor of the hotpot knapsack project to the right page of the team guide in workflow/guide/ when they are stuck, when a hook, CI check or rule refuses something, when they are about to skip or break a workflow step, or when they ask how the team workflow works. A reminder to the person, not a gate.
---

The guide in `workflow/guide/` is written for the person coding, in Vietnamese. It is advice. This skill helps that person find the right page at the moment they need it. It never blocks anyone.

## When to use it

- The person is stuck or says they do not know what to do next.
- A hook, a CI check, or a rule just refused something and the person does not know why.
- You notice the person is about to do something the guide warns against (see "Speak up once" below).
- The person asks how the team workflow, prompts or review process work.

## Steps

1. **Find the situation.** Match the error text or what the person said to a row of the table below. If none fits, read `workflow/guide/README.md` and pick the closest page.
2. **Read the section** of the guide page you are about to recommend. Do not answer from memory; the page is the source and it may have changed.
3. **Tell the person, in Vietnamese and in a few lines:** what went wrong (quote the real message if there is one), the guide page and section that covers it, and the one next action. No lecture.
4. **Offer to do the fix** when it is inside the person's current task and reversible. Do not run anything destructive without their say.

| Situation | Guide page |
| --- | --- |
| Starting a session, setting up the machine, turning an idea into an issue | `workflow/guide/01-khoi-tao.md` |
| Working an issue: exploring, planning, implementing in steps, self-review | `workflow/guide/02-vong-lap-lam-task.md` |
| Finished code: opening the PR, asking another AI to cross-check, asking the leader, answering review comments | `workflow/guide/03-ket-thuc-task.md` |
| Tests red, values not 295 or 1.089, hook refusal, CI policy red, merge conflict, AI invented a function, AI deleted code, `Co-authored-by` line, AI forgot the rules | `workflow/guide/04-tinh-huong.md` |
| Wants to skip a step, or a rule seems to block a reasonable thing | `workflow/guide/05-khi-nao-duoc-pha-le.md` |
| The person is the leader or a code owner (Hai Long): reviewing, merging, opening work | `workflow/guide/06-danh-cho-leader.md` |
| Kick-off of a coding round, the first prompt of an issue | `workflow/guide/07-bat-dau-dot-code.md` |

## The guide is flexible

- If the person wants to skip or change a step, say in one line what that costs, then let them. Suggest a `Deviation:` line in the pull request summary and move on.
- Do not repeat a reminder the person has already dismissed, and do not treat a skipped guide step as an error.
- The exception is the list "Máy sẽ chặn" in `workflow/guide/05-khi-nao-duoc-pha-le.md`: no AI co-author or byline, no push to `main`, no secrets, nothing from `local/`, and the naming, removal and dependency checks. Tooling rejects these anyway. Tell the person that plainly and point them to the leader if they really need one.

## Speak up once

Say it once, briefly, and continue if they carry on:

- They are about to commit or push on `main`.
- They are coding with no issue, or the change is large and there is no plan.
- They are about to commit AI-written code they have not read (`git diff` not looked at).
- They tell you a check "passed" and you cannot see the command or its result.
- They ask you to use a library that does the search for us (the teacher grades algorithms "cài đặt lại từ đầu"), to change a default parameter after KB1 started, or to edit a file of another module (AGENTS.md P8, R18, R19).
- They ask you to add a dependency or change a formula of `docs/01` without the leader's decision (R6).

## Not allowed

Do not edit anything in `workflow/guide/` unless the leader asked for it. If a page is wrong or missing something, tell the person to raise it with the leader.
