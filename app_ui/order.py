"""Khối 5: Đơn gọi đề xuất. Chủ khối: module D (P7-D3). Đặc tả: docs/07 mục 4, issue #29.

Khối này chỉ dựng bài (build_problem) và gọi solve; mọi số khác lấy từ hotpot/ để hiển thị.
"""

from __future__ import annotations

import json
from collections.abc import Mapping

import streamlit as st

from app_ui import state
from app_ui.format import format_qty
from hotpot.data import Dish, Instance
from hotpot.model import APPETITE_G, Problem, build_problem, qty
from hotpot.solver import solve

MSG_NO_POT_MONEY = "Ngân sách chưa đủ tiền nồi"
MSG_PINS_TOO_BIG = "Các món đã ghim đã vượt ngân sách hoặc sức ăn"

# ---- phần thuần (không đụng st) để test ----


def freeze_inputs(ss: Mapping) -> str:
    """Chuỗi đóng băng của mọi đầu vào ảnh hưởng lời giải, dùng làm khoá cache (docs/07 mục 6).

    Thiếu một thành phần (ghim, bỏ món, decay, nguồn menu) thì đổi nó mà đơn không đổi, nên liệt kê đủ.
    Tập và dict được sắp thứ tự để cùng dữ liệu luôn ra cùng chuỗi.
    """
    members = ss["members"]
    data = {
        "menu": ss["menu_source"],
        "members": [[p["name"], p["appetite"]] for p in members],
        "votes": [
            sorted((d, v) for d, v in ss["votes"].get(p["name"], {}).items() if v) for p in members
        ],
        "budget": int(ss["budget"]),
        "pot_size": ss["pot_size"],
        "broths": list(ss["broths"][: ss["pot_size"]]),
        "mode": ss["mode"],
        "decay": ss["decay"],
        "pins": sorted(ss["pins"].items()),
        "bans": sorted(ss["bans"]),
    }
    return json.dumps(data, ensure_ascii=False, sort_keys=True)


def build_instance(ss: Mapping, menu: list[Dish], broths: dict[str, dict]) -> Instance:
    """Dựng Instance từ trạng thái bàn ăn; sao chép phiếu, ghim, bỏ món để không đụng vào session_state."""
    members = ss["members"]
    prices = {b: v["price"] for b, v in broths.items()}
    return Instance(
        dishes=menu,
        appetites_g=[float(APPETITE_G[p["appetite"]]) for p in members],
        budget=int(ss["budget"]),
        pot_price=state.pot_price(ss["pot_size"], ss["broths"], prices),
        votes=[dict(ss["votes"].get(p["name"], {})) for p in members],
        r=ss["decay"],
        pins=dict(ss["pins"]),
        bans=set(ss["bans"]),
    )


def infeasible_message(P: Problem) -> str:
    """Câu báo vô nghiệm (docs/01 mục 5, docs/12 chốt 8): thiếu tiền nồi hay ghim quá tay."""
    return MSG_NO_POT_MONEY if P.cap_money0 < 0 else MSG_PINS_TOO_BIG


# ---- lời giải có cache ----


@st.cache_data(max_entries=32, show_spinner="Đang tính…")
def solve_cached(key: str, mode: str, _inst: Instance) -> tuple[Problem, dict | None]:
    """Dựng bài và giải; vô nghiệm thì không gọi solve và trả (P, None).

    Khoá cache chỉ gồm key và mode; _inst có gạch dưới đầu nên Streamlit không băm nó (Instance có set).
    """
    P = build_problem(_inst)
    if P.infeasible:
        return P, None
    return P, solve(P, mode=mode, quick=False)


# ---- callback và giao diện ----


def _on_unpin(dish_id: str) -> None:
    st.session_state["pins"].pop(dish_id, None)


def _render_pins(menu: list[Dish]) -> None:
    """Chốt 51: vô nghiệm do ghim thì vẫn liệt kê món đang ghim để người dùng gỡ được."""
    by_id = {d.id: d for d in menu}
    for dish_id, s in sorted(st.session_state["pins"].items()):
        d = by_id.get(dish_id)
        if d is None:
            continue
        c_name, c_btn = st.columns([3, 1.4], vertical_alignment="center")
        c_name.markdown(f"**{d.name}** · ghim ≥ {format_qty(qty(d, s))}")
        c_btn.button("Bỏ ghim", key=f"order_unpin_{dish_id}", on_click=_on_unpin, args=(dish_id,))


def render() -> None:
    """Khối 5: Đơn gọi đề xuất. Chủ khối: module D (P7-D3)."""
    ss = st.session_state
    st.subheader("Đơn gọi đề xuất")
    menu, broths = state.get_menu(), state.get_broths()
    if not menu or broths is None:
        st.info(state.PENDING_MSG)
        return
    inst = build_instance(ss, menu, broths)
    P, res = solve_cached(freeze_inputs(ss), ss["mode"], inst)
    if res is None:
        # chốt 65: vẫn giữ inst để khối 8 vẽ được đường cong
        ss["last_result"] = {"inst": inst, "P": P, "res": None, "levels_abs": {}}
        st.error(infeasible_message(P))
        _render_pins(menu)
        return
    levels_abs = {x.dish.id: x.m + t for x, t in zip(P.dishes, res["levels"], strict=True)}
    ss["last_result"] = {"inst": inst, "P": P, "res": res, "levels_abs": levels_abs}
    st.info("Đang làm (#29)")
