---
name: hotpot-new-issue
description: Turn a task idea into a correctly formed GitHub issue for the hotpot knapsack project (feature, bug, chore), written in Vietnamese, with a plan code, a module, a file list and checkable acceptance criteria. Use when someone wants to create, file, log or plan a task, before any code is written.
---

Create one issue that another person or AI can pick up and finish without asking questions. Do not write code.

**The issue is written in Vietnamese**, title and body (AGENTS.md R14). The form headings below are Vietnamese; use them exactly. Keep in their original form: code names, file paths, commands, and quoted error messages.

## Steps

1. **Understand the request.** If what or why is unclear, ask at most three short questions, in Vietnamese. Do not guess the goal.
2. **Check for duplicates.** `gh issue list --state open --search "<2 or 3 keywords>" --limit 10`. If an open issue already covers it, show it and stop.
3. **Find the plan item and the module.** Read `workflow/plan/README.md` (the list of plan codes such as `P3-B1`) and `workflow/plan/so-huu.md` (which module owns which file). Never invent a plan code. If no plan item covers the idea, or the idea is in the "Ngoài phạm vi" list of `docs/00-tong-quan.md` section 7, create no code issue: tell the requester to ask the leader.
4. **Pick the form.** `feature` (new behaviour: an algorithm, an app block, an experiment script), `bug` (wrong result or behaviour), `chore` (dependency, tooling, docs, report). Never create a `removal` issue; only the leader does.
5. **Fill the body with the same headings as the form** in `.github/ISSUE_TEMPLATE/<form>.yml` (the CLI cannot open the form). Each heading is a level 3 heading (`### Bối cảnh`). Feature form:
   - `Bối cảnh` (five lines for a newcomer, including an AI), `Mã việc kế hoạch` (also keep a line `Plan item: P3-B1`), `Module` (A to E)
   - `Làm gì và vì sao`
   - `Tiêu chí nghiệm thu`: a checklist, each line checkable by a command or by looking at the app. For an algorithm, the values it must produce (295, 1.089, agreement with PuLP on N small instances); always "`pytest -q` qua hết, `ruff check .` sạch"
   - `Tài liệu phải đọc`: exact sections of `docs/`, and the JavaScript function in `reference/demo_chot_mon_lau.html` when porting
   - `Hàm, lớp, trường sẽ dùng`: only names found in `docs/05` and the algorithm documents, each with its document; never a name you made up
   - `File được tạo hoặc sửa`: full paths, one per line, marked [tạo] or [sửa]. Every file must belong to the module in `Module` (`so-huu.md`)
   - `Các bước đề nghị`, `Cấm đụng`, `Phụ thuộc` (plan codes that must be on `main` first), `Ngoài phạm vi`, `Tài liệu cần cập nhật`, `Tự kiểm trước khi mở Pull Request`, `Quy mô` (checkbox)
   Bug form: `Mã việc kế hoạch`, `Module`, `Các bước tái hiện` (command, data, seed), `Kết quả mong đợi và kết quả thực tế`, `Môi trường`, `File được tạo hoặc sửa`, `Cấm đụng`. Chore form: `Bối cảnh`, `Mã việc kế hoạch`, `Làm gì và vì sao`, `Tiêu chí nghiệm thu`, `File được phép sửa`, `Các bước đề nghị`, `Cấm đụng`, `Phụ thuộc`, `Tự kiểm trước khi mở Pull Request`.
6. **Check the size.** One module, half a day to one day of work, one pull request. If it is bigger or needs files of two modules, split it and create the pieces. The teacher grades the task distribution: keep the load of the five modules even, and say so if a split makes it uneven.
7. **Show the draft first** when the person asked to see it, and create only after they say so. Otherwise go on.
8. **Create it.** Title: an imperative Vietnamese sentence, no prefix, no issue number, for example `Cài đặt A* có cận trên min hai tài nguyên`. Then:
   `gh issue create --title "<title>" --body-file <file> --label "type:<type>" --label "area:<area>" --label "module:<a-e>"`
   Write the body file under `local/` so it never gets committed. Add `--assignee <login>` only when the requester asked for that person; the owner of the module is the usual choice. Never assign an issue to someone on your own.
9. **Fill the plan.** Tell the leader the issue number so the `Issue` column of `workflow/plan/README.md` gets it (only the leader edits that file).
10. **Report**, in Vietnamese, the issue URL and number, and which acceptance criteria you could not make specific and why.

## Not allowed

No emoji, no AI attribution, no invented plan code, module or function name, nothing from the out-of-scope list, no label outside `.github/NAMING.md`, and no issue body in English.
