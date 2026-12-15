"""Khối 1: Bàn ăn. Chủ khối: module D (P7-D1). Đặc tả: docs/07 mục 3, issue #16."""

from __future__ import annotations

import streamlit as st

from app_ui import state

APPETITE_LABELS = {"it": "Ăn ít", "vua": "Ăn vừa", "nhieu": "Ăn nhiều"}
MENU_LABELS = {"demo": "Menu minh hoạ", "that": "Menu thực tế"}


# ---- phần thuần (không đụng st) để test ----


def default_new_name(members: list[dict]) -> str:
    """"Bạn N" với N tăng tới khi không trùng tên nào."""
    taken = {m["name"] for m in members}
    n = len(members) + 1
    while f"Bạn {n}" in taken:
        n += 1
    return f"Bạn {n}"


def rename_member(members: list[dict], votes: dict, i: int, new: str) -> bool:
    """Đổi tên người i và chuyển khoá votes. False (không đổi gì) nếu tên trống hoặc trùng người khác."""
    new = new.strip()
    old = members[i]["name"]
    if not new or any(m["name"] == new for j, m in enumerate(members) if j != i):
        return False
    if new != old:
        members[i]["name"] = new
        votes[new] = votes.pop(old, {})
    return True


def delete_member(members: list[dict], votes: dict, i: int) -> bool:
    """Xoá người i; không bao giờ xoá người cuối cùng."""
    if len(members) <= 1:
        return False
    votes.pop(members.pop(i)["name"], None)
    return True


def add_member(members: list[dict], votes: dict, name: str) -> str:
    """Thêm người mới sức ăn vừa, trả tên đã dùng (tên trống hoặc trùng thì tự đặt "Bạn N")."""
    name = name.strip()
    if not name or any(m["name"] == name for m in members):
        name = default_new_name(members)
    members.append({"name": name, "appetite": "vua"})
    votes[name] = {}
    return name


def menu_reset_values(members: list[dict]) -> dict:
    """Đổi menu thì id món khác nhau: xoá phiếu, ghim, bỏ món và kết quả cũ (docs/12 chốt 74)."""
    return {
        "votes": {m["name"]: {} for m in members},
        "pins": {},
        "bans": set(),
        "last_result": None,
        "compare_result": None,
        "curve_result": None,
        "active_member": 0,
    }


# ---- callback và giao diện ----


def _refresh_widgets() -> None:
    """Chỉ số người đổi nên xoá khoá widget để lấy lại giá trị từ members; phiếu về người đầu (chốt 52)."""
    state.clear_widget_keys()
    st.session_state["active_member"] = 0


def _on_preset(name: str) -> None:
    st.session_state["table_pending"] = not state.apply_preset(name)


def _on_menu_source() -> None:
    ss = st.session_state
    new = ss["table_menu"]
    if new == ss["menu_source"]:
        return
    if not state.MENU_PATHS[new].exists():  # menu thực tế do việc #34 đưa vào
        ss["table_menu"] = ss["menu_source"]
        st.toast("Menu thực tế chưa có dữ liệu (#34)")
        return
    ss["menu_source"] = new
    ss.update(menu_reset_values(ss["members"]))
    state.clear_widget_keys()


def _on_rename(i: int) -> None:
    ss = st.session_state
    members = ss["members"]
    if rename_member(members, ss["votes"], i, ss[f"table_name_{i}"]):
        ss[f"table_name_{i}"] = members[i]["name"]
        ss["active_member"] = 0
        for key in [k for k in ss if k.startswith("vote_")]:
            del ss[key]
    else:
        ss[f"table_name_{i}"] = members[i]["name"]
        st.toast("Tên trống hoặc đã có trong bàn")


def _on_appetite(i: int) -> None:
    st.session_state["members"][i]["appetite"] = st.session_state[f"table_app_{i}"]


def _on_delete(i: int) -> None:
    ss = st.session_state
    if delete_member(ss["members"], ss["votes"], i):
        _refresh_widgets()


def _on_add() -> None:
    ss = st.session_state
    add_member(ss["members"], ss["votes"], ss.get("table_new_name", ""))
    _refresh_widgets()


def render() -> None:
    """Khối 1: Bàn ăn. Chủ khối: module D (P7-D1)."""
    ss = st.session_state
    members = ss["members"]
    st.subheader(f"Bàn ăn ({len(members)} người)")

    # Nút bàn mẫu đặt trước danh sách (demo dòng 118)
    b10, b4 = st.columns(2, gap="small")
    b10.button("Bàn mẫu 10 người", key="table_preset_10", on_click=_on_preset, args=("ban_10_nguoi",),
               width="stretch")  # fmt: skip
    b4.button("Bàn mẫu 4 người", key="table_preset_4", on_click=_on_preset, args=("ban_4_nguoi",),
              width="stretch")  # fmt: skip
    if ss.pop("table_pending", False):
        st.info(state.PENDING_MSG)

    ss.setdefault("table_menu", ss["menu_source"])
    st.radio(
        "Menu", list(MENU_LABELS), format_func=MENU_LABELS.get, key="table_menu", horizontal=True,
        on_change=_on_menu_source,
    )  # fmt: skip

    for i, m in enumerate(members):
        # Gán sẵn rồi tạo widget không có value= (tránh cảnh báo của Streamlit)
        ss.setdefault(f"table_name_{i}", m["name"])
        ss.setdefault(f"table_app_{i}", m["appetite"])
        # Gọn cho sidebar (giao diện #60): tên, sức ăn, nút xoá nhỏ trên một dòng
        c_name, c_app, c_del = st.columns([3, 2.2, 0.85], vertical_alignment="center", gap="small")
        c_name.text_input(
            f"Tên người {i + 1}", key=f"table_name_{i}", label_visibility="collapsed",
            on_change=_on_rename, args=(i,),
        )  # fmt: skip
        c_app.selectbox(
            f"Sức ăn của {m['name']}", list(APPETITE_LABELS), format_func=APPETITE_LABELS.get,
            key=f"table_app_{i}", label_visibility="collapsed", on_change=_on_appetite, args=(i,),
        )  # fmt: skip
        c_del.button(
            "Xoá", key=f"table_del_{i}", type="tertiary", disabled=len(members) <= 1, on_click=_on_delete,
            args=(i,), help=f"Xoá {m['name']} khỏi bàn",
        )  # fmt: skip

    c_new, c_add = st.columns([3, 1.6], vertical_alignment="bottom", gap="small")
    c_new.text_input(
        "Tên người mới", key="table_new_name", placeholder="Tên người mới", label_visibility="collapsed"
    )
    c_add.button("Thêm người", key="table_add", on_click=_on_add, width="stretch")
    st.caption("Sức ăn đồ nhúng mỗi người (giả định của nhóm): ăn ít 300 g, vừa 450 g, nhiều 600 g.")
