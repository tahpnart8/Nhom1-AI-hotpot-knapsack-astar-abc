"""Khối 8: Nếu đổi ngân sách thì sao?. Chủ khối: module C (P7-C1).

Cùng file có mục "Được thích nhưng chưa gọi" của khối 5 (render_unordered, docs/12 chốt 47).
Đặc tả: docs/07 mục 3, 4, 6; issue #32; docs/12 chốt 62, 64, 65, 67. App chỉ gọi hotpot/, không tự giải.
"""

from __future__ import annotations

import json
from html import escape

import streamlit as st
from matplotlib.figure import Figure

from app_ui.format import format_money, format_score
from hotpot.whatif import budget_curve, explain_unordered

RED = "#C8243A"  # chấm ngân sách hiện tại, như demo
INK = "#1F2328"  # màu chữ đậm cho đường cong
COLS = [3.0, 0.6, 2.7]  # tỉ lệ cột của mục "Được thích nhưng chưa gọi"
# Leader chốt trong issue #32 (từ review PR #39): đường cong giải nhanh, khối 5 giải đầy đủ
QUICK_NOTE = (
    "Đường cong dùng bản giải nhanh nên một số mức chỉ là đơn gần tốt nhất; "
    "đơn gọi ở khối 5 được giải đầy đủ."
)
HOLLOW = ("bound", "bound_root", "astar_limit")  # mức chưa chứng minh tối ưu: vẽ chấm rỗng
# Trạng thái trống trước khi bấm nút (leader góp ý UX trong PR #63): hình đường cong mờ do nhóm tự vẽ bằng SVG
EMPTY_TITLE = "Thêm tiền thì cả bàn vui thêm bao nhiêu?"
EMPTY_POINTS = (
    "Bấm nút để giải lại đơn gọi ở khoảng 15 mức ngân sách, từ khoảng 40% tới 180% ngân sách hiện tại.",
    "Mất khoảng 3 đến 5 giây; bình chọn, sức ăn, ghim và bỏ món giữ nguyên.",
    "Chấm đỏ là ngân sách đang chọn; đường phẳng dần là chỗ thêm tiền không còn đáng.",
)
EMPTY_SVG = (
    '<svg class="hdl-empty-art" viewBox="0 0 320 130" aria-hidden="true" focusable="false">'
    '<path d="M18 112H306M18 76H306M18 40H306" stroke="currentColor" stroke-opacity=".14"'
    ' stroke-width="1.5"/>'
    '<path d="M20 112C70 84 98 56 142 44S238 26 304 22" fill="none" stroke="currentColor"'
    ' stroke-opacity=".38" stroke-width="3.5" stroke-linecap="round" stroke-dasharray="2 9"/>'
    '<g fill="currentColor" fill-opacity=".3"><circle cx="20" cy="112" r="4"/><circle cx="62" cy="88" r="4"/>'
    '<circle cx="100" cy="62" r="4"/><circle cx="190" cy="34" r="4"/><circle cx="246" cy="27" r="4"/>'
    '<circle cx="304" cy="22" r="4"/></g>'
    '<circle cx="142" cy="44" r="8" fill="#C8243A"/><circle cx="142" cy="44" r="14" fill="#C8243A"'
    ' fill-opacity=".18"/>'
    "</svg>"
)


# ---- Hàm thuần (test được, không đụng st) ----


def _curve_key(inst) -> str:
    """Khoá đóng băng của đầu vào đường cong: đổi ngân sách, phiếu, ghim, bỏ món, r hay menu thì khoá đổi."""
    data = {
        "budget": inst.budget,
        "pot_price": inst.pot_price,
        "appetites_g": list(inst.appetites_g),
        "r": inst.r,
        "votes": [sorted((d, v) for d, v in vote.items() if v > 0) for vote in inst.votes],
        "pins": sorted(inst.pins.items()),
        "bans": sorted(inst.bans),
        "menu": [[d.id, d.price, d.hp, d.g, d.half] for d in inst.dishes],
    }
    return json.dumps(data, sort_keys=True, ensure_ascii=False)


def _current_score(P, res: dict) -> float:
    """Tổng điểm của đơn hiện tại = "Tổng điểm" khối 5 (đã cộng điểm ghim); vô nghiệm là 0 như đường cong."""
    if P.infeasible:
        return 0.0
    return res["value"] + P.forced_value


def _curve_message(curve: list[dict], budget: int, cur_score: float) -> str:
    """Câu dưới đường cong, theo demo JS dòng 484; chuỗi rỗng khi không đủ điểm để nói."""
    if len(curve) < 2:
        return ""
    step = curve[1]["budget"] - curve[0]["budget"]  # bước do budget_curve chọn, không tự tính lại
    j = next((i for i, c in enumerate(curve) if c["budget"] >= budget + 2 * step), None)
    if j is None:
        return ""
    return (
        f"Thêm {format_money(curve[j]['budget'] - budget)} thì tổng điểm từ {format_score(cur_score)} "
        f"lên {format_score(curve[j]['value'])}. Đường phẳng dần khi sức ăn bắt đầu chặn trước tiền, "
        "và vì điểm mỗi đĩa thêm giảm dần."
    )


def _curve_at(curve: list[dict], budget: int) -> float | None:
    """Giá trị đường cong tại một mức ngân sách (nội suy tuyến tính như nét vẽ); None khi nằm ngoài đường."""
    for a, b in zip(curve, curve[1:], strict=False):  # từng cặp mức liền nhau
        if a["budget"] <= budget <= b["budget"]:
            t = (budget - a["budget"]) / (b["budget"] - a["budget"])
            return a["value"] + t * (b["value"] - a["value"])
    if curve and curve[0]["budget"] == budget:  # đường chỉ có một điểm
        return curve[0]["value"]
    return None


def _needs_quick_note(curve: list[dict], budget: int, cur_score: float) -> bool:
    """Chấm đỏ (khối 5, giải đầy đủ) cao hơn đường cong ở cùng mức ngân sách thì cần dòng QUICK_NOTE."""
    at = _curve_at(curve, budget)
    return at is not None and cur_score > at + 1e-6


def _pin_buttons(half: bool) -> list[tuple[str, int]]:
    """Nút ghim theo mức tuyệt đối s.

    Món có nửa phần: s = 1 là nửa phần, s = 2 là 1 phần; món không có nửa phần: s = 1 là 1 phần.
    """
    return [("Ghim nửa", 1), ("Ghim 1 phần", 2)] if half else [("Ghim 1 phần", 1)]


def _unordered_rows(inst, P, levels: list[int]) -> list[dict]:
    """Dòng của mục "Được thích nhưng chưa gọi": {id, name, V, text, buttons}, theo thứ tự menu.

    Lý do lấy từ explain_unordered (kể cả món bị bỏ, chốt 62). Nút (nhãn, s): s là mức tuyệt đối để ghim,
    None là nút "Gọi lại" món đã bỏ.
    """
    half = {d.id: d.half for d in inst.dishes}
    rows = []
    for u in explain_unordered(inst, P, levels):
        buttons = [("Gọi lại", None)] if u["banned"] else _pin_buttons(half[u["id"]])
        rows.append({"id": u["id"], "name": u["name"], "V": u["V"], "text": u["reason"], "buttons": buttons})
    return rows


def _figure(curve: list[dict], budget: int, cur_score: float) -> Figure:
    """Đường tổng điểm theo ngân sách, chấm đỏ tại ngân sách hiện tại (demo JS dòng 459–470, 483).

    Mức đã chứng minh tối ưu (hay vô nghiệm) là chấm đặc; mức bound, bound_root, astar_limit là chấm rỗng,
    kèm chú giải, theo hướng dẫn của leader trong issue #32.
    """
    xs = [c["budget"] for c in curve]
    ys = [c["value"] for c in curve]
    # tỉ lệ khoảng 3,2 : 1 như demo; Figure (không qua pyplot) không giữ hình qua các lần chạy lại
    fig = Figure(figsize=(8, 2.5))
    ax = fig.subplots()
    ax.plot(xs, ys, color=INK, linewidth=2)
    full = [c for c in curve if c["status"] not in HOLLOW]
    quick = [c for c in curve if c["status"] in HOLLOW]
    if full:
        ax.plot(
            [c["budget"] for c in full],
            [c["value"] for c in full],
            "o",
            color=INK,
            markersize=4,
            label="đã chứng minh tối ưu",
        )
    if quick:
        ax.plot(
            [c["budget"] for c in quick],
            [c["value"] for c in quick],
            "o",
            markersize=5,
            markerfacecolor="white",
            markeredgecolor=INK,
            markeredgewidth=1.5,
            label="đơn gần tốt nhất",
        )
        ax.legend(loc="lower right", fontsize=8, frameon=False)
    ax.plot([budget], [cur_score], "o", color=RED, markersize=9)
    x_ticks = [xs[0], budget, xs[-1]]
    ax.set_xticks(x_ticks, [format_score(t / 1000) + "k" for t in x_ticks])
    lo, hi = min(ys), max(ys)
    y_ticks = [lo, (lo + hi) / 2, hi]
    ax.set_yticks(y_ticks, [format_score(t) for t in y_ticks])
    ax.grid(axis="y", color="#E5E5E5")
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    fig.tight_layout()
    return fig


def empty_html() -> str:
    """Trạng thái trống của tab "Nếu đổi ngân sách": hình đường cong mờ và ba gạch đầu dòng."""
    items = "".join(f"<li>{escape(t)}</li>" for t in EMPTY_POINTS)
    return (
        f'<div class="hdl-empty">{EMPTY_SVG}<div class="hdl-empty-text">'
        f'<div class="hdl-empty-title">{escape(EMPTY_TITLE)}</div><ul>{items}</ul></div></div>'
    )


# ---- Giao diện ----


def render() -> None:
    """Khối 8: Nếu đổi ngân sách thì sao?. Chủ khối: module C (P7-C1)."""
    ss = st.session_state
    st.subheader("Nếu đổi ngân sách thì sao?")
    st.caption(
        "Chạy lại với nhiều mức ngân sách, giữ nguyên bình chọn và sức ăn. Chấm đỏ là ngân sách hiện tại."
    )
    lr = ss.get("last_result")
    if lr is None:  # chưa có lời giải của khối 5
        st.markdown(empty_html(), unsafe_allow_html=True)
        st.button("Vẽ đường cong", key="whatif_draw", type="primary", disabled=True)
        return
    inst, P, res = lr["inst"], lr["P"], lr["res"]
    key = _curve_key(inst)
    # Chỗ cho trạng thái trống, đặt trước nút; chỉ điền khi chưa có đường cong để hiện
    empty = st.container()
    # Chỉ tính khi bấm nút (docs/07 mục 6); giữ kết quả trong curve_result để còn hiện ở các lần
    # chạy lại (chốt 64)
    if st.button("Vẽ đường cong", key="whatif_draw", type="primary"):
        with st.spinner("Đang tính…"):
            ss["curve_result"] = {"key": key, "points": budget_curve(inst)}
    cr = ss.get("curve_result")
    if cr is None or cr["key"] != key or not cr["points"]:
        # chưa bấm, hoặc đầu vào đã đổi nên đường cũ tự ẩn cho tới khi bấm lại
        with empty:
            st.markdown(empty_html(), unsafe_allow_html=True)
        return
    cur_score = _current_score(P, res)
    _draw(cr["points"], inst.budget, cur_score)
    message = _curve_message(cr["points"], inst.budget, cur_score)
    if message:
        st.caption(message)
    if _needs_quick_note(cr["points"], inst.budget, cur_score):
        st.caption(QUICK_NOTE)


def _draw(curve: list[dict], budget: int, cur_score: float) -> None:
    """Vẽ đường cong vào trang (spec #32 mục 1)."""
    st.pyplot(_figure(curve, budget, cur_score))


def _pin(dish_id: str, s: int) -> None:
    st.session_state["pins"][dish_id] = s


def _unban(dish_id: str) -> None:
    st.session_state["bans"].discard(dish_id)


def render_unordered() -> None:
    """Mục "Được thích nhưng chưa gọi" trong khối 5; app_ui/order.py in tiêu đề rồi gọi hàm này (chốt 47)."""
    lr = st.session_state.get("last_result")
    if lr is None or lr["res"] is None:  # chưa giải, hoặc vô nghiệm (khối 5 ghi res = None)
        return
    rows = _unordered_rows(lr["inst"], lr["P"], lr["res"]["levels"])
    if not rows:
        st.caption("Mọi món được thích đều đã có trong đơn.")
        return
    # Giao diện #60: mỗi món một dòng gọn, nút ghim nằm ngang; lớp hdl-* do app_ui/theme.py tô
    with st.container(key="whatif_unordered"):
        head = st.columns(COLS, vertical_alignment="bottom", gap="small")
        head[0].markdown('<div class="hdl-th hdl-cell hdl-left">Món</div>', unsafe_allow_html=True)
        head[1].markdown('<div class="hdl-th hdl-cell">Điểm 1 phần</div>', unsafe_allow_html=True)
        for row in rows:
            c = st.columns(COLS, vertical_alignment="center", gap="small")
            c[0].markdown(
                f'<div class="hdl-item"><div class="hdl-item-name">{escape(row["name"])}</div>'
                f'<div class="hdl-item-sub">{escape(row["text"])}</div></div>',
                unsafe_allow_html=True,
            )
            score = format_score(row["V"])
            c[1].markdown(f'<div class="hdl-cell hdl-score">{score}</div>', unsafe_allow_html=True)
            with c[2].container(horizontal=True, horizontal_alignment="right", gap="small"):
                for label, s in row["buttons"]:
                    if s is None:
                        st.button(label, key=f"whatif_unban_{row['id']}", on_click=_unban, args=(row["id"],))
                    else:
                        key = f"whatif_pin_{row['id']}_{s}"
                        st.button(label, key=key, on_click=_pin, args=(row["id"], s))
