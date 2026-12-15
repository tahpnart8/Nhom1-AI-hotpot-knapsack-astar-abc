---
trigger: always_on
description: Names, formulas, scope and file ownership come from the documents and the issue, never from memory; applies to every task
---

# Source of truth

The full text is `AGENTS.md` sections 6 and 7. These points are repeated because tools most often break them.

- The model is `docs/01-mo-hinh-toan.md`; signatures and result keys are `docs/05-kien-truc-code.md`; the algorithms are `docs/02` to `docs/04` and the JavaScript in `reference/`. A name or formula that is not there: stop and ask in the issue, never invent it.
- If `docs/` and the reference code disagree, stop and ask; do not pick one.
- Default parameters (SN 20, limit 40, MCN 150, r 0,6) are frozen once the experiments KB1 to KB3 start.
- Out of scope (`docs/00-tong-quan.md` section 7) is never built, not even as a stub.
- Touch only the files the issue lists. Other modules' files are not yours (`workflow/plan/so-huu.md`).
- A gap or a disagreement between the issue and the documents: comment on the issue in Vietnamese and wait.
