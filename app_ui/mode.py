"""Khối 3: Cách xếp món. Chủ khối: module D (P7-D2). Đặc tả: docs/07 mục 3, issue #28."""

from __future__ import annotations

import streamlit as st

MODES = [("auto", "Tự động"), ("astar", "Chính xác (A*)"), ("abc", "Nhanh (ABC)")]
MODE_INFO = {
    "auto": "ABC tìm nhanh một đơn gọi, rồi A* kiểm chứng trong tối đa 1,5 giây và báo đơn tốt đến đâu.",
    "astar": (
        "A* duyệt cây quyết định để tìm đơn tốt nhất; "
        "với bàn đông người có thể chạm giới hạn thời gian."
    ),
    "abc": "Đàn ong ABC cho kết quả trong tích tắc, không bảo đảm tốt nhất.",
}
# Ghi đúng float trong list, không tính x / 100, để khoá cache của lời giải không lệch (0.7000000000000001)
DECAYS = [0.5, 0.6, 0.7, 0.8]


def decay_label(r: float) -> str:
    return f"{round(r * 100)}%"


def _on_mode() -> None:
    st.session_state["mode"] = st.session_state["mode_select"]


def _on_decay() -> None:
    st.session_state["decay"] = st.session_state["mode_decay"]


def render() -> None:
    """Khối 3: Cách xếp món. Chủ khối: module D (P7-D2)."""
    ss = st.session_state
    st.subheader("Cách xếp món")

    # Gán sẵn khoá widget từ trạng thái rồi tạo widget không có index= (tránh cảnh báo của Streamlit)
    ss.setdefault("mode_select", ss["mode"])
    ss.setdefault("mode_decay", ss["decay"])
    st.radio(
        "Chế độ", [code for code, _ in MODES], format_func=dict(MODES).get, key="mode_select",
        horizontal=True, label_visibility="collapsed", on_change=_on_mode,
    )  # fmt: skip
    st.caption(MODE_INFO[ss["mode"]])
    st.selectbox(
        "Gọi thêm đĩa cùng món: mỗi đĩa sau còn", DECAYS, format_func=decay_label, key="mode_decay",
        on_change=_on_decay,
    )  # fmt: skip
    st.caption("điểm của đĩa trước")
