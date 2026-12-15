"""Khối 5: Đơn gọi đề xuất. Chủ khối: module D (P7-D3). Đặc tả: docs/07 mục 4, issue #29.

Khối này chỉ dựng bài (build_problem) và gọi solve; mọi số khác lấy từ hotpot/ để hiển thị.
"""

from __future__ import annotations

import json
from collections.abc import Mapping

import streamlit as st

from app_ui import state
from hotpot.data import Dish, Instance
from hotpot.model import APPETITE_G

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


# ---- giao diện ----


def render() -> None:
    """Khối 5: Đơn gọi đề xuất. Chủ khối: module D (P7-D3)."""
    ss = st.session_state
    st.subheader("Đơn gọi đề xuất")
    menu, broths = state.get_menu(), state.get_broths()
    if not menu or broths is None:
        st.info(state.PENDING_MSG)
        return
    build_instance(ss, menu, broths)
    st.info("Đang làm (#29)")
