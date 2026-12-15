"""Khối 6: Một món được mã hoá thế nào. Chủ khối: module A (P7-A1). Đặc tả: docs/07 mục 3, issue #30.

Khối cho thấy biến nguyên s của một món ứng với cách gọi thật nào, tốn bao nhiêu tiền, bao nhiêu gam
và được bao nhiêu điểm. Mọi số lấy từ hotpot.model; ở đây không viết lại công thức nào.
"""

import dataclasses
from collections.abc import Mapping

import pandas as pd
import streamlit as st

from app_ui import state
from app_ui.format import (
    format_grams,
    format_money,
    format_num1,
    format_order_text,
    format_score,
)
from hotpot.data import Dish, Instance
from hotpot.model import APPETITE_G, EPS, build_problem, cost_of, gram_of, qty, value_of

TITLE = "Một món được mã hoá thế nào"
LABEL = "Chọn món để xem bảng mức"
INTRO = (
    "Mỗi món chỉ có **một biến nguyên s** = số nửa phần quy đổi. Bảng cho thấy mỗi giá trị của s ứng "
    "với cách gọi thật nào, tốn bao nhiêu và được bao nhiêu điểm với bình chọn hiện tại. "
    "Dòng tô màu là mức đang được chọn."
)
COLUMNS = ["s", "Lượng", "Cách gọi thật", "Tiền", "Gam", "Điểm", "Điểm thêm"]
# cùng tông --chili-soft của demo, đọc được cả nền tối
CUR_STYLE = "background-color: rgba(200, 36, 58, 0.18)"
DEFAULT_DISH = "bo1"  # món mở sẵn như demo dòng 441 (bước 2 của kịch bản bảo vệ)

# ---- phần thuần (không đụng st) để test ----


def _portion_text(d: Dish, s: int) -> str:
    """Cách gọi thật của mức s (demo portionText dòng 256); s = 0 là "không gọi" (chốt 71)."""
    if s == 0:
        return "không gọi"
    return format_order_text(s, d.half)


def _level_table(
    d: Dish, V: int, r: float, cap_money0: int, cap_gram0: float, cur: int
) -> tuple[list[dict], int, int]:
    """Bảng mức s = 0..show của món d, đúng renderLevels của demo (dòng 448-455).

    Trả (các dòng số thô, trần S, mức hiện cuối cùng show). `render` mới định dạng số.
    """
    S = 0  # trần tính từ 0 như demo, kể cả món đã ghim (docs/01 mục 4 tính theo cap trước ghim)
    while gram_of(d, S + 1) <= cap_gram0 + EPS and cost_of(d, S + 1) <= cap_money0:
        S += 1
    show = min(S, max(8, cur + 2))  # luôn thấy 9 mức đầu, và hai mức sau dòng đang chọn
    rows = []
    for s in range(show + 1):
        v = value_of(d, s, V, r)
        rows.append(
            {
                "s": s,
                "qty": qty(d, s),
                "text": _portion_text(d, s),
                "cost": cost_of(d, s),
                "grams": gram_of(d, s),
                "value": v,
                "gain": None if s == 0 else v - value_of(d, s - 1, V, r),
            }
        )
    return rows, S, show


def _build_instance(menu: list[Dish], broths: Mapping[str, dict], ss: Mapping) -> Instance:
    """Dựng Instance của bàn hiện tại từ các khoá session_state (docs/07 mục 5).

    votes của Instance theo thứ tự members; người chưa có phiếu thì để dict rỗng.
    """
    members = ss["members"]
    prices = {k: v["price"] for k, v in broths.items()}
    return Instance(
        dishes=list(menu),
        appetites_g=[float(APPETITE_G[m["appetite"]]) for m in members],
        budget=int(ss["budget"]),
        pot_price=state.pot_price(ss["pot_size"], ss["broths"], prices),
        votes=[dict(ss["votes"].get(m["name"], {})) for m in members],
        r=float(ss["decay"]),
        pins=dict(ss["pins"]),
        bans=set(ss["bans"]),
    )


def _instance_from_state() -> Instance | None:
    """Instance của bàn hiện tại; None khi menu hoặc vị nồi chưa có dữ liệu (#11).

    state.py chưa có hàm công khai dựng Instance nên khối tự dựng từ session_state.
    """
    menu, broths = state.get_menu(), state.get_broths()
    if not menu or broths is None:
        return None
    return _build_instance(menu, broths, st.session_state)


def _dish_votes(P_all, dish_id: str) -> int:
    """V_d của món trong bài chưa ghim, chưa bỏ: món bị Bỏ món vẫn có V, món không ai thích V = 0."""
    return next((x.V for x in P_all.dishes if x.dish.id == dish_id), 0)


def _current_level(last_result: dict | None, dish_id: str) -> int:
    """Mức s tuyệt đối của món trong lời giải gần nhất (chốt 40: levels_abs, đã gồm phần ghim).

    Chưa có lời giải (khối 5 chưa chạy) hoặc bài vô nghiệm thì 0, như levelsOf của demo.
    """
    if not last_result:
        return 0
    return int(last_result.get("levels_abs", {}).get(dish_id, 0))


def _format_table(rows: list[dict]) -> pd.DataFrame:
    """Đổi số thô sang chữ kiểu Việt Nam, đúng 7 cột như demo dòng 452."""
    return pd.DataFrame(
        {
            "s": r["s"],
            "Lượng": format_num1(r["qty"]),
            "Cách gọi thật": r["text"],
            "Tiền": format_money(r["cost"]),
            # demo hiện gam không đơn vị; tên cột đã nói là gam
            "Gam": format_grams(r["grams"]).removesuffix(" g"),
            "Điểm": format_score(r["value"]),
            "Điểm thêm": "" if r["gain"] is None else "+" + format_score(r["gain"]),
        }
        for r in rows
    )[COLUMNS]


def _highlight(df: pd.DataFrame, cur: int):
    """Tô dòng có s == cur (demo dòng 103, tr.cur)."""
    return df.style.apply(lambda row: [CUR_STYLE if row["s"] == cur else ""] * len(row), axis=1)


def _note(d: Dish, S: int, show: int, V: int, r: float, cap_gram0: float) -> str:
    """Ghi chú dưới bảng, chép đúng demo dòng 454: trần S, số mức đang hiện và ý nghĩa của V."""
    text = (
        f"Bàn này cho phép tối đa s = {S} ({format_num1(qty(d, S))} phần), suy ra từ sức ăn "
        f"{format_grams(cap_gram0)} và ngân sách; bảng chỉ hiện {show + 1} mức đầu. "
    )
    if V <= 0:
        return text + "Chưa ai thích món này nên mọi mức đều 0 điểm."
    one = value_of(d, 2 if d.half else 1, V, r)  # điểm của 1 phần = V vì u(1) = 1
    return text + (
        f"Điểm bình chọn của món: {format_num1(one / 10)} × 10 = {format_score(one)}. "
        'Cột "Điểm thêm" giảm dần: đó là lý do thuật toán không dồn tiền vào một món.'
    )


def render() -> None:
    """Khối 6: Một món được mã hoá thế nào. Chủ khối: module A (P7-A1)."""
    st.subheader(TITLE)
    inst = _instance_from_state()
    if inst is None:
        st.info(state.PENDING_MSG)
        return
    st.caption(INTRO)
    by_id = {d.id: d for d in inst.dishes}
    ids = list(by_id)
    index = ids.index(DEFAULT_DISH) if DEFAULT_DISH in ids else 0
    dish_id = st.selectbox(LABEL, ids, index=index, format_func=lambda i: by_id[i].name)
    d = by_id[dish_id]
    P = build_problem(inst)
    P_all = build_problem(dataclasses.replace(inst, pins={}, bans=set()))
    V = _dish_votes(P_all, d.id)
    cur = _current_level(st.session_state.get("last_result"), d.id)
    rows, S, show = _level_table(d, V, inst.r, P.cap_money0, P.cap_gram0, cur)
    st.dataframe(_highlight(_format_table(rows), cur), hide_index=True, width="stretch")
    st.caption(_note(d, S, show, V, inst.r, P.cap_gram0))
