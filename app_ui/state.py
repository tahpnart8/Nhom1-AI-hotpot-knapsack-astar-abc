"""Trạng thái chung của app qua st.session_state (docs/07 mục 5, docs/12 chốt 25-29, 50, 52).

Các khối khác chỉ đọc, ghi trạng thái qua đây. Hàm "thuần" (không đụng st) để test được.
"""

from __future__ import annotations

from pathlib import Path

import streamlit as st

from hotpot.data import Dish, load_broths, load_menu, load_preset
from hotpot.model import APPETITE_G

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
MENU_PATHS = {"demo": DATA_DIR / "menu_demo.csv", "that": DATA_DIR / "menu.csv"}
BROTHS_PATH = DATA_DIR / "broths_demo.csv"
PRESETS_PATH = DATA_DIR / "presets_demo.json"
PRESET_NAMES = ("ban_4_nguoi", "ban_10_nguoi")
PENDING_MSG = "Đang chờ dữ liệu (#11)"

# Tiền tố khoá widget; mỗi lần đổi cấu trúc bàn thì xoá để widget lấy lại giá trị từ trạng thái.
WIDGET_PREFIXES = ("table_", "pot_", "vote_")


def default_state() -> dict:
    """Giá trị khởi tạo khi chưa có dữ liệu bàn mẫu (P1-A1 chưa xong)."""
    return {
        "members": [{"name": "Bạn 1", "appetite": "vua"}],
        "votes": {"Bạn 1": {}},
        "budget": 300_000,
        "pot_size": 2,
        "broths": ["mala", "cachua"],
        "active_member": 0,
        "mode": "auto",
        "decay": 0.6,
        "pins": {},
        "bans": set(),
        "last_result": None,
        "menu_source": "demo",
        "compare_result": None,  # khối 7 (chốt 42)
        "curve_result": None,  # khối 8 (chốt 42)
    }


STATE_KEYS = tuple(default_state())


def preset_state(name: str) -> dict | None:
    """Đọc bàn mẫu thành các khoá trạng thái; None nếu dữ liệu chưa có (NotImplementedError)."""
    appetite_of = {g: k for k, g in APPETITE_G.items()}
    try:
        inst = load_preset(str(PRESETS_PATH), name, load_menu(str(MENU_PATHS["demo"])))
    except NotImplementedError:
        return None
    names = list(inst.meta["names"])
    members = [
        {"name": n, "appetite": appetite_of[int(g)]} for n, g in zip(names, inst.appetites_g, strict=True)
    ]
    votes = {n: {d: v for d, v in vote.items() if v > 0} for n, vote in zip(names, inst.votes, strict=True)}
    return {
        "members": members,
        "votes": votes,
        "budget": int(inst.budget),
        "pot_size": int(inst.meta["pot_size"]),
        "broths": list(inst.meta["broths"]),
    }


def clear_widget_keys() -> None:
    """Xoá khoá widget (table_, pot_, vote_), không đụng khoá trạng thái như pot_size."""
    for key in [k for k in st.session_state if k.startswith(WIDGET_PREFIXES) and k not in STATE_KEYS]:
        del st.session_state[key]


def init_state() -> None:
    """Gọi đầu app.py. Chỉ gán khoá chưa có, không ghi đè khi Streamlit chạy lại."""
    first_run = "members" not in st.session_state
    for key, value in default_state().items():
        if key not in st.session_state:
            st.session_state[key] = value
    if first_run:
        apply_preset("ban_10_nguoi")  # như demo dòng 492; chưa có dữ liệu thì giữ giá trị mặc định


def apply_preset(name: str) -> bool:
    """Nạp bàn mẫu; giữ mode, decay. Trả False (không đổi gì) khi dữ liệu chưa có."""
    new = preset_state(name)
    if new is None:
        return False
    st.session_state.update(new)
    st.session_state.update(active_member=0, pins={}, bans=set(), last_result=None)
    st.session_state.update(compare_result=None, curve_result=None)
    clear_widget_keys()
    return True


def reset_votes_view() -> None:
    """Khi thêm, xoá hay đổi tên người: về người đầu, xoá khoá phiếu của widget (chốt 52)."""
    st.session_state["active_member"] = 0
    for key in [k for k in st.session_state if k.startswith("vote_")]:
        del st.session_state[key]


def get_menu() -> list[Dish]:
    """Menu đang dùng theo menu_source; rỗng khi dữ liệu chưa có (chốt 50)."""
    try:
        return load_menu(str(MENU_PATHS[st.session_state.get("menu_source", "demo")]))
    except NotImplementedError:
        return []


@st.cache_data
def _broths_cached() -> dict[str, dict]:
    return load_broths(str(BROTHS_PATH))


def get_broths() -> dict[str, dict] | None:
    """{id vị: {"name", "price"}} (chốt 25); None khi dữ liệu chưa có."""
    try:
        return _broths_cached()  # ngoại lệ không bị cache
    except NotImplementedError:
        return None


def pot_price(pot_size: int, broths: list[str], prices: dict[str, int]) -> int:
    """Tiền nồi = tổng giá các vị của pot_size ngăn đầu (docs/12 chốt 9)."""
    return sum(prices[b] for b in broths[:pot_size])


def gram_capacity(members: list[dict]) -> int:
    """Sức ăn cả bàn (gam)."""
    return sum(APPETITE_G[m["appetite"]] for m in members)


def extend_broths(broths: list[str], pot_size: int, all_ids: list[str]) -> list[str]:
    """Đủ vị cho pot_size ngăn: thêm vị chưa chọn theo thứ tự file (chốt 27). Giảm ngăn thì giữ nguyên."""
    out = list(broths)
    for b in all_ids:
        if len(out) >= pot_size:
            break
        if b not in out:
            out.append(b)
    return out
