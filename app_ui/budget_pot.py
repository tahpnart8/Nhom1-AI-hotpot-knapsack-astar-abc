"""Khối 2: Ngân sách và nồi lẩu. Chủ khối: module D (P7-D1). Đặc tả: docs/07 mục 3, issue #16."""

from __future__ import annotations

import streamlit as st

from app_ui import state
from app_ui.format import format_grams, format_money

POT_SIZES = [1, 2, 4]
FEE_NOTE = "Nếu quán tính phí theo đầu người (ví dụ quầy gia vị), hãy nhập ngân sách đã trừ phí này."


def pot_line(pot: int, budget: int, gram_cap: float) -> str:
    """Dòng tóm tắt dưới khối (demo dòng 383)."""
    return (
        f"Tiền nồi {format_money(pot)} được trừ trước; còn {format_money(max(0, budget - pot))} "
        f"cho đồ nhúng. Sức ăn cả bàn: {format_grams(gram_cap)}."
    )


def _on_budget() -> None:
    st.session_state["budget"] = int(st.session_state["pot_budget"])


def _on_pot_size() -> None:
    ss = st.session_state
    ss["pot_size"] = int(ss["pot_size_select"])
    known = state.get_broths() or {}
    # Tăng ngăn thì thêm vị chưa chọn; giảm ngăn thì giữ phần dư (chốt 27)
    ss["broths"] = state.extend_broths(ss["broths"], ss["pot_size"], list(known))


def _on_broth(k: int) -> None:
    st.session_state["broths"][k] = st.session_state[f"pot_broth_{k}"]


def render() -> None:
    """Khối 2: Ngân sách và nồi lẩu. Chủ khối: module D (P7-D1)."""
    ss = st.session_state
    st.subheader("Ngân sách và nồi lẩu")

    # Gán sẵn khoá widget từ trạng thái, rồi tạo widget không có value= (tránh cảnh báo)
    ss.setdefault("pot_budget", int(ss["budget"]))
    st.number_input(
        "Tổng ngân sách cả bàn (đ)", min_value=0, step=50_000, key="pot_budget", on_change=_on_budget
    )
    if ss["menu_source"] == "that":  # chỉ menu thực tế có phí theo đầu người (docs/12 chốt 74)
        st.caption(FEE_NOTE)

    ss.setdefault("pot_size_select", ss["pot_size"])
    st.selectbox(
        "Nồi lẩu", POT_SIZES, format_func=lambda k: f"{k} ngăn", key="pot_size_select",
        on_change=_on_pot_size,
    )  # fmt: skip

    broths = state.get_broths()
    gram_cap = state.gram_capacity(ss["members"])
    if broths is None:
        st.info(state.PENDING_MSG)
        st.caption(f"Sức ăn cả bàn: {format_grams(gram_cap)}.")
        return

    pot_size = ss["pot_size"]
    # Đổi số ngăn lúc chưa có dữ liệu vị thì broths có thể ngắn hơn pot_size; bù lại trước khi dùng chỉ số k
    ss["broths"] = state.extend_broths(ss["broths"], pot_size, list(broths))
    cols = st.columns(pot_size)
    for k, col in enumerate(cols):
        ss.setdefault(f"pot_broth_{k}", ss["broths"][k])
        col.selectbox(
            f"Vị ngăn {k + 1}", list(broths), format_func=lambda b: broths[b]["name"],
            key=f"pot_broth_{k}", on_change=_on_broth, args=(k,),
        )  # fmt: skip
    prices = {b: v["price"] for b, v in broths.items()}
    st.caption(pot_line(state.pot_price(pot_size, ss["broths"], prices), ss["budget"], gram_cap))
