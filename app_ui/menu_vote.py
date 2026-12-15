"""Khối 4: Menu và bình chọn. Chủ khối: module D (P7-D2). Đặc tả: docs/07 mục 3, issue #28."""

from __future__ import annotations

import streamlit as st

from app_ui import state
from app_ui.format import format_grams, format_money
from hotpot.data import Dish

HINT = (
    "Bấm nút bên phải mỗi món: **Không** → **Thích** (1) → **Rất thích** (2). Bình chọn chỉ tạo "
    "**điểm ưu tiên**, không bắt buộc phải gọi; muốn chắc chắn gọi thì bấm **Ghim** ở phần kết quả."
)


# ---- phần thuần (không đụng st) để test ----


def group_by_cat(dishes: list[Dish]) -> list[tuple[str, list[Dish]]]:
    """Nhóm món theo Dish.cat, thứ tự nhóm là thứ tự xuất hiện đầu tiên; trong nhóm giữ thứ tự menu."""
    groups: dict[str, list[Dish]] = {}
    for d in dishes:
        groups.setdefault(d.cat, []).append(d)
    return list(groups.items())


def dish_meta(d: Dish) -> str:
    """Dòng phụ của món (demo dòng 400): "169.000 đ · 200 g · nửa phần 93.000 đ"."""
    tail = f"nửa phần {format_money(d.hp)}" if d.half else "không có nửa phần"
    return f"{format_money(d.price)} · {format_grams(d.g)} · {tail}"


# ---- callback và giao diện ----


def _on_active() -> None:
    st.session_state["active_member"] = st.session_state["vote_active"]


def _render_active_member() -> None:
    ss = st.session_state
    members = ss["members"]
    # Vừa xoá người thì active_member có thể vượt cuối danh sách; vote_active bị xoá thì gán lại từ đây
    ss["active_member"] = min(ss["active_member"], len(members) - 1)
    ss.setdefault("vote_active", ss["active_member"])
    st.caption("Đang chấm cho:")
    st.radio(
        "Đang chấm cho", list(range(len(members))), format_func=lambda i: members[i]["name"],
        key="vote_active", horizontal=True, label_visibility="collapsed", on_change=_on_active,
    )  # fmt: skip


def render() -> None:
    """Khối 4: Menu và bình chọn. Chủ khối: module D (P7-D2)."""
    st.subheader("Menu và bình chọn")
    _render_active_member()
    st.caption(HINT)

    menu = state.get_menu()
    if not menu:
        st.info(state.PENDING_MSG)
        return
    groups = group_by_cat(menu)
    for tab, (_cat, dishes) in zip(st.tabs([cat for cat, _ in groups]), groups, strict=True):
        with tab:
            for d in dishes:
                st.markdown(f"**{d.name}**")
                st.caption(dish_meta(d))
