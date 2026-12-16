"""Khối 4: Menu và bình chọn. Chủ khối: module D (P7-D2). Đặc tả: docs/07 mục 3, issue #28."""

from __future__ import annotations

from html import escape

import streamlit as st

from app_ui import state
from app_ui.format import format_grams, format_money
from hotpot.data import Dish

HINT = (
    "Mỗi món chọn thẳng một mức: **Không**, **Thích** (1) hoặc **Rất thích** (2). Bình chọn chỉ tạo "
    "**điểm ưu tiên**, không bắt buộc phải gọi; muốn chắc chắn gọi thì bấm **Ghim** ở phần kết quả."
)
# Màu vòng tròn của từng người (demo dòng 223)
COLORS = [
    "#C8243A", "#2C6FB7", "#2D7D52", "#8A4FBF", "#B26B00", "#127A80",
    "#9C3D6E", "#5B6B2E", "#C2410C", "#4338CA", "#0F766E", "#A21CAF",
]  # fmt: skip
VOTE_LABELS = ["Không", "Thích", "Rất thích"]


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


def next_vote(cur: int) -> int:
    """Vòng Không (0) → Thích (1) → Rất thích (2) → Không."""
    return (cur + 1) % 3


def cast_vote(votes: dict[str, dict[str, int]], name: str, dish_id: str) -> int:
    """Đổi phiếu của `name` cho món theo vòng; về 0 thì xoá khoá (docs/07 mục 5). Trả mức mới."""
    mine = votes.setdefault(name, {})
    v = next_vote(mine.get(dish_id, 0))
    if v:
        mine[dish_id] = v
    else:
        mine.pop(dish_id, None)
    return v


def set_vote(votes: dict[str, dict[str, int]], name: str, dish_id: str, v: int) -> None:
    """Đặt thẳng phiếu của `name` cho món (0, 1, 2); về 0 thì xoá khoá như cast_vote (docs/07 mục 5)."""
    mine = votes.setdefault(name, {})
    if v:
        mine[dish_id] = v
    else:
        mine.pop(dish_id, None)


def vote_count(votes: dict[str, dict[str, int]], name: str) -> int:
    """Số món người này đã chấm (Thích hoặc Rất thích)."""
    return sum(1 for v in votes.get(name, {}).values() if v > 0)


def active_index(value: object, current: int, n: int) -> int:
    """Chỉ số người đang chấm lấy từ giá trị của hàng "Đang chấm cho".

    Nhãn có số món đã chấm ("An · 7"), nên chấm thêm một món là nhãn đổi. Ở lần bấm kế tiếp, Streamlit có
    thể trả về nhãn cũ dạng chuỗi thay vì chỉ số; khi đó giữ người đang chấm, không đổi người.
    """
    if isinstance(value, int) and not isinstance(value, bool) and 0 <= value < n:
        return value
    return min(current, n - 1)


def member_label(name: str, count: int) -> str:
    """Nhãn người trong hàng "Đang chấm cho": "An · 7"; chưa chấm món nào thì chữ xám (Markdown của radio)."""
    text = f"{name} · {count}"
    return text if count else f":gray[{text}]"


def dish_card_html(d: Dish, banned: bool, chips: str = "") -> str:
    """Món trình bày như một dòng trong cuốn thực đơn (giao diện #60): tên, đường chấm, giá.

    Dòng dưới là gam, nhãn nửa phần và vòng tên người đã thích (chips, đã escape sẵn) ở cuối dòng.
    Cùng thông tin với dish_meta.
    """
    half = (
        f'<span class="hdl-pill">nửa phần {format_money(d.hp)}</span>'
        if d.half
        else '<span class="hdl-pill hdl-pill-off">không có nửa phần</span>'
    )
    ban = '<span class="hdl-pill hdl-pill-ban">đã bỏ khỏi đơn</span>' if banned else ""
    # Vòng tên người thích nằm cuối dòng phụ (đẩy sang phải) để mỗi món thấp hơn, chừa chỗ cho ô bình chọn
    who = f'<span class="hdl-dish-who">{chips}</span>' if chips else ""
    return (
        f'<div class="hdl-dish{" hdl-dish-banned" if banned else ""}">'
        '<div class="hdl-dish-line">'
        f'<span class="hdl-dish-name">{escape(d.name)}</span><span class="hdl-dots"></span>'
        f'<span class="hdl-dish-price">{format_money(d.price)}</span></div>'
        f'<div class="hdl-dish-sub"><span>{format_grams(d.g)}</span>{half}{ban}{who}</div></div>'
    )


def cat_title_html(cat: str, count: int) -> str:
    """Tiêu đề trang trí của một nhóm món, kiểu đầu trang thực đơn."""
    return f'<div class="hdl-menu-cat"><span>{escape(cat)}</span><small>{count} món</small></div>'


def initial(name: str) -> str:
    """Chữ cái đầu viết hoa của tên; tên rỗng thì "?" (demo dòng 392)."""
    name = name.strip()
    return name[0].upper() if name else "?"


def voters(members: list[dict], votes: dict[str, dict[str, int]], dish_id: str) -> list[tuple[int, str, int]]:
    """Những người đã chấm món > 0, theo thứ tự bàn: (chỉ số, tên, mức)."""
    out = []
    for i, m in enumerate(members):
        v = votes.get(m["name"], {}).get(dish_id, 0)
        if v > 0:
            out.append((i, m["name"], v))
    return out


def voter_chips_html(members: list[dict], votes: dict[str, dict[str, int]], dish_id: str) -> str:
    """Vòng tròn chữ cái đầu: đậm với Rất thích, mờ 0,5 với Thích; tên đã escape."""
    chips = []
    for i, name, v in voters(members, votes, dish_id):
        tip = f"{escape(name)}: {'rất thích' if v == 2 else 'thích'}"
        chips.append(
            f'<span title="{tip}" style="display:inline-block;width:1.6em;height:1.6em;line-height:1.6em;'
            f"border-radius:50%;text-align:center;color:#fff;font-size:.8em;margin-right:3px;"
            f'background:{COLORS[i % len(COLORS)]};opacity:{1 if v == 2 else 0.5}">'
            f"{escape(initial(name))}</span>"
        )
    return "".join(chips)


# ---- callback và giao diện ----


def _on_vote(dish_id: str) -> None:
    ss = st.session_state
    # Lấy tên ngay lúc bấm, không giữ tên cũ trong biến (votes khoá theo tên)
    v = ss[f"vote_{dish_id}"]
    set_vote(ss["votes"], ss["members"][ss["active_member"]]["name"], dish_id, 0 if v is None else int(v))


def _on_active() -> None:
    ss = st.session_state
    ss["active_member"] = active_index(ss["vote_active"], ss["active_member"], len(ss["members"]))
    ss["vote_active"] = ss["active_member"]


def _render_active_member() -> None:
    ss = st.session_state
    members = ss["members"]
    # Vừa xoá người thì active_member có thể vượt cuối danh sách; vote_active bị xoá thì gán lại từ đây
    ss["active_member"] = min(ss["active_member"], len(members) - 1)
    if active_index(ss.get("vote_active"), -1, len(members)) < 0:  # chưa có hoặc là nhãn cũ (chuỗi)
        ss["vote_active"] = ss["active_member"]
    st.caption("Đang chấm cho (số món mỗi người đã chấm; tên xám là chưa chấm món nào):")
    votes = ss["votes"]
    st.radio(
        "Đang chấm cho", list(range(len(members))),
        format_func=lambda i: member_label(members[i]["name"], vote_count(votes, members[i]["name"])),
        key="vote_active", horizontal=True, label_visibility="collapsed", on_change=_on_active,
    )  # fmt: skip


def _render_dish(d: Dish) -> None:
    ss = st.session_state
    me = ss["members"][ss["active_member"]]["name"]
    mine = ss["votes"].get(me, {}).get(d.id, 0)
    c_name, c_vote = st.columns([4, 3], vertical_alignment="center", gap="small")
    banned = d.id in ss["bans"]  # chỉ tô mờ, vẫn chấm được
    chips = voter_chips_html(ss["members"], ss["votes"], d.id)
    c_name.markdown(dish_card_html(d, banned, chips), unsafe_allow_html=True)
    # Ba mức hiện cùng lúc, bấm thẳng vào mức muốn (leader góp ý UX trong PR #63). Gán giá trị trước khi
    # tạo widget để đổi người đang chấm thì nút theo phiếu của người đó; required nên luôn có một mức.
    ss[f"vote_{d.id}"] = mine
    c_vote.segmented_control(
        f"Bình chọn {d.name}", [0, 1, 2], format_func=VOTE_LABELS.__getitem__, key=f"vote_{d.id}",
        required=True, on_change=_on_vote, args=(d.id,), label_visibility="collapsed", width="stretch",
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
    for tab, (cat, dishes) in zip(st.tabs([cat for cat, _ in groups]), groups, strict=True):
        with tab:
            st.markdown(cat_title_html(cat, len(dishes)), unsafe_allow_html=True)
            for d in dishes:
                _render_dish(d)
