"""Khối 6: Một món được mã hoá thế nào. Chủ khối: module A (P7-A1). Đặc tả: docs/07 mục 3, issue #30.

Khối cho thấy biến nguyên s của một món ứng với cách gọi thật nào, tốn bao nhiêu tiền, bao nhiêu gam
và được bao nhiêu điểm. Mọi số lấy từ hotpot.model; ở đây không viết lại công thức nào.
"""

import streamlit as st

from app_ui.format import format_order_text
from hotpot.data import Dish
from hotpot.model import EPS, cost_of, gram_of, qty, value_of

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


def render() -> None:
    """Khối 6: Một món được mã hoá thế nào. Chủ khối: module A (P7-A1)."""
    st.subheader("Một món được mã hoá thế nào")
    st.info("Đang làm (P7-A1)")
