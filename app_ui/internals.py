"""Khối 7: Bên trong thuật toán. Chủ khối: module B (P7-B1).

Chỉ đọc last_result (khối 5 ghi, chốt 40) và gọi solve; không tự tính thuật toán (AGENTS.md mục 3).
Hàm có gạch dưới đầu là hàm thuần, không đụng st, để test được (chốt 43).
"""

from __future__ import annotations

import math

import streamlit as st
from matplotlib.figure import Figure
from matplotlib.ticker import FuncFormatter

from app_ui.format import format_score

DASH = "–"
NOT_RUN = "không chạy"
CHILI = "#C8243A"  # màu nét đứt cận trên của demo
CURVE_NOTE = (
    "Đường hội tụ ABC (chưa tính phần đã ghim): điểm tốt nhất theo vòng lặp, SN = 20, limit = 40. "
    "Nét đứt là cận trên do A* hoặc cận lạc quan cho."
)
NO_CURVE_NOTE = "Chế độ A* không dùng ABC nên không có đường hội tụ."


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


def _curve_data(res: dict | None) -> tuple[list[float], float | None] | None:
    """(history, U) để vẽ; None khi không có ABC hoặc history quá ngắn. history và U chưa cộng ghim."""
    if res is None or res["abc"] is None or len(res["abc"]["history"]) <= 1:
        return None
    U = res["U"]
    return list(res["abc"]["history"]), U if U is not None and math.isfinite(U) else None


def _convergence_figure(hist: list[float], U: float | None) -> Figure:
    """Đường hội tụ ABC và nét đứt cận trên U (demo dòng 459–470, 475)."""
    fig = Figure(figsize=(7, 2.9))  # không dùng pyplot để khỏi giữ hình trong trạng thái toàn cục
    ax = fig.subplots()
    n = len(hist)
    ax.plot(range(n), hist, linewidth=2)
    if U is not None:
        ax.axhline(U, linestyle="--", color=CHILI)
        ax.annotate("cận trên U", xy=(n - 1, U), xytext=(0, 3), textcoords="offset points",
                    ha="right", va="bottom", color=CHILI)
    lo, hi = min(hist) * 0.97, max([U or 0, *hist]) * 1.01
    if hi > lo:
        ax.set_ylim(lo, hi)
    ax.set_xticks([0, round(n / 2), n - 1])
    ax.set_xlabel("Vòng lặp")
    ax.set_ylabel("Điểm tốt nhất")
    ax.yaxis.set_major_formatter(FuncFormatter(lambda y, _pos: format_score(y)))
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    fig.tight_layout()
    return fig


def _render_curve(res: dict | None) -> None:
    data = _curve_data(res)
    if data is None:
        st.caption(NO_CURVE_NOTE)
        return
    st.pyplot(_convergence_figure(*data))
    st.caption(CURVE_NOTE)


def render() -> None:
    """Khối 7: Bên trong thuật toán. Chủ khối: module B (P7-B1)."""
    st.subheader("Bên trong thuật toán")
    lr = st.session_state.get("last_result")
    P = lr["P"] if lr else None
    res = lr["res"] if lr else None
    _render_metrics(P, res)
    _render_curve(res)
