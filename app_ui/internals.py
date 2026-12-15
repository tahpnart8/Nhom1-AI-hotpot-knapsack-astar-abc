"""Khối 7: Bên trong thuật toán. Chủ khối: module B (P7-B1).

Chỉ đọc last_result (khối 5 ghi, chốt 40) và gọi solve; không tự tính thuật toán (AGENTS.md mục 3).
Hàm có gạch dưới đầu là hàm thuần, không đụng st, để test được (chốt 43).
"""

from __future__ import annotations

import streamlit as st

from app_ui.format import format_score

DASH = "–"
NOT_RUN = "không chạy"


def _ms(time_s: float) -> str:
    return f"{format_score(round(time_s * 1000))} ms"


def _metrics(P, res: dict | None) -> list[tuple[str, str]]:
    """Sáu ô số theo demo dòng 472–474; P là None khi chưa giải, res là None khi vô nghiệm."""
    rows = [
        ("Món được xét (biến nguyên)", format_score(len(P.dishes)) if P is not None else DASH),
        ("Tổng số mức lựa chọn", format_score(sum(x.T + 1 for x in P.dishes)) if P is not None else DASH),
        ("Thời gian", _ms(res["time_s"]) if res is not None else DASH),  # chốt 44: đã là tổng
    ]
    a = res["astar"] if res is not None else None
    b = res["abc"] if res is not None else None
    rows.append(("A*: nút mở rộng", format_score(a["nodes_expanded"]) if a else (NOT_RUN if res else DASH)))
    rows.append(("A*: OPEN lớn nhất", format_score(a["open_max"]) if a else DASH))
    rows.append(("ABC: số lần đánh giá", format_score(b["evals"]) if b else (NOT_RUN if res else DASH)))
    return rows


def _render_metrics(P, res: dict | None) -> None:
    rows = _metrics(P, res)
    for start in (0, 3):
        cols = st.columns(3)
        for col, (label, value) in zip(cols, rows[start:start + 3], strict=True):
            col.metric(label, value)


def render() -> None:
    """Khối 7: Bên trong thuật toán. Chủ khối: module B (P7-B1)."""
    st.subheader("Bên trong thuật toán")
    lr = st.session_state.get("last_result")
    P = lr["P"] if lr else None
    res = lr["res"] if lr else None
    _render_metrics(P, res)
