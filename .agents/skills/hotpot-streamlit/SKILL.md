---
name: hotpot-streamlit
description: How to build a block of the Streamlit app "Chốt món lẩu nhóm" so the nine blocks look like one app built by one team; block order and content from docs/07, state only in st.session_state, Vietnamese number format, no algorithm in the UI, caching, and the ownership fence of app_ui/. Use before you write or change app.py or anything under app_ui/, and again before you open the pull request.
---

Four people build blocks of one app. Without one rule set it looks like four apps. This skill is that rule set. What each block shows lives in `docs/07-app-streamlit.md`; this file says how to build it. Read `hotpot-code` too: everything it says about plain Python applies here.

## 1. One block, one file, one owner

- Each block of `docs/07` section 3 lives in its own file under `app_ui/` and exposes one function `render(...)`. `app.py` only lays the blocks out and calls `render` in the documented order. Who owns which file: `workflow/plan/so-huu.md` section 2.
- You edit only your block's file. Need something from another block, a new state key or a helper in `app_ui/format.py`? Ask its owner in your issue; do not add it yourself.

## 2. No algorithm in the UI

- A block calls `hotpot/` (`build_problem`, `solve`, `to_order`, ...) and shows the result. It never computes money, grams, scores, bounds or certificates itself (AGENTS.md P2). If a number you need is not returned by `hotpot/`, that is an issue for the module that owns the function.
- The solve call is wrapped in `@st.cache_data`, keyed by a frozen copy of the input (members, votes, budget, pot, mode, r, pins, bans) as `docs/07` section 6 says. "Vẽ đường cong" and "So sánh 3 chế độ" run only when their button is pressed.

## 3. State only in `st.session_state`

- The keys are the ones of `docs/07` section 5 (`members`, `votes`, `budget`, `pot_size`, `broths`, `active_member`, `mode`, `decay`, `pins`, `bans`, `last_result`), read and written through `app_ui/state.py`. No module-level variables that hold user data.
- Every widget that changes state has a stable `key=` so a rerun does not reset it.

## 4. Same look everywhere

- **Text** in Vietnamese with accents, exactly as `docs/07` and `docs/04` section 1 word it (certificate messages, reasons "chưa gọi", button labels "Giữ lượng này", "Bỏ ghim", "Bỏ món", "Ghim nửa", "Ghim 1 phần", "Gọi lại"). No emoji.
- **Numbers** only through `app_ui/format.py`: money `2.988.000 đ`, quantity `2,5 phần`, grams `4.650 g`, scores `1.089`. Never `f"{x:,}"` directly in a block.
- **Colours of meaning**: green for `proved`, yellow for `bound` and `bound_root`, red for `astar_limit`, infeasible, and a usage bar at 97 % or more (`docs/07` section 4). Use `st.success`, `st.warning`, `st.error` for those, not custom colours.
- **Layout widgets** as suggested in `docs/07` section 3 (`st.columns`, `st.tabs`, `st.expander`, `st.metric`, `st.dataframe`). Before using a Streamlit function or argument, check it exists in the installed version (`python -c "import streamlit; print(streamlit.__version__)"` and the official API reference); do not invent one (R2).
- No brand name of a real restaurant anywhere (P10).

## 5. Every block handles the unhappy path

- Infeasible problem (budget below pot price, pins over budget or appetite): show the message of `docs/01` section 5 step 7 and hide the tables.
- A function of another module still raises `NotImplementedError`: show a short `st.info("Khối này đang chờ ... (issue #N)")`, never a stack trace.
- Empty table, no votes yet: say what to do next ("Hãy chấm món cho ít nhất một người").

## 6. Before you open the pull request

Paste this list into the pull request and tick only what is true:

- [ ] Only my block's file (and what the issue lists) changed.
- [ ] No money, gram, score or bound computed in `app_ui/`; everything comes from `hotpot/`.
- [ ] State only through `app_ui/state.py`; numbers only through `app_ui/format.py`.
- [ ] `streamlit run app.py` opens without error; with the 10-person sample table the app shows 1.089 and "Đã chứng minh" (once `solve` is on `main`).
- [ ] The unhappy paths of section 5 shown at least once.
- [ ] Screenshot of the block attached.
- [ ] `ruff check .` and `pytest -q` pass.
