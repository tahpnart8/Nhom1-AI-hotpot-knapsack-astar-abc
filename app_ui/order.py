"""Khối 5: Đơn gọi đề xuất. Chủ khối: module D (P7-D3). Đặc tả: docs/07 mục 4, issue #29.

Khối này chỉ dựng bài (build_problem) và gọi solve; mọi số khác lấy từ hotpot/ để hiển thị.
"""

from __future__ import annotations

import json
from collections.abc import Mapping
from html import escape

import streamlit as st

from app_ui import state, theme
from app_ui.format import (
    format_grams,
    format_money,
    format_num1,
    format_order_text,
    format_pct,
    format_qty,
    format_score,
)
from app_ui import whatif as whatif_ui  # tránh nhầm với hotpot.whatif
from app_ui.menu_vote import COLORS, initial
from hotpot.data import Dish, Instance
from hotpot.model import APPETITE_G, DishLevels, Problem, build_problem, cost_of, gram_of, qty, value_of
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


def order_totals(inst: Instance, P: Problem, res: dict, levels_abs: dict[str, int]) -> dict:
    """Tổng của đơn để hiển thị: điểm (gồm điểm ghim), tiền gồm nồi, gam, số phần, tiền mỗi người.

    cost_of, gram_of, qty chỉ dùng để cộng lại số đã có, không tính thuật toán (docs/07 mục 4).
    """
    cost, grams, portions = inst.pot_price, 0.0, 0.0
    for x in P.dishes:
        s = levels_abs.get(x.dish.id, 0)
        if s > 0:
            cost += cost_of(x.dish, s)
            grams += gram_of(x.dish, s)
            portions += qty(x.dish, s)
    return {
        "score": res["value"] + res["forced_value"],  # quên forced thì bấm Giữ lượng này điểm bị tụt
        "cost": cost,
        "grams": grams,
        "portions": portions,
        "per_head": cost / len(inst.appetites_g),
    }


def totals_texts(totals: dict) -> dict[str, str]:
    """Chữ của ba số lớn: Tổng điểm, Mỗi người trả, Tổng số phần."""
    return {
        "score": format_score(totals["score"]),
        "per_head": format_money(totals["per_head"]),
        "portions": format_num1(totals["portions"]),
    }


def cert_message(res: dict) -> tuple[str, str]:
    """(loại, câu) của dòng chứng nhận theo status (docs/04 mục 1); loại: success, warning hay error.

    Dấu sao của A* viết \\* để Markdown không hiểu là in nghiêng.
    """
    status = res["status"]
    if status == "proved":
        return "success", (
            "**Đã chứng minh:** đây là đơn gọi được tổng điểm cao nhất với ngân sách và sức ăn này."
        )
    if status == "bound":
        return "warning", (
            f"**Đạt ít nhất {format_pct(res['ratio'])}** mức tốt nhất có thể. A\\* chưa duyệt hết cây "
            "trong thời gian cho phép, nhưng đã có cận trên để chứng nhận."
        )
    if status == "bound_root":
        return "warning", (
            "**ABC không tự chứng minh được là tốt nhất.** So với cận trên lạc quan, đơn này "
            f"**đạt ít nhất {format_pct(res['ratio'])}**."
        )
    if status == "astar_limit":
        nodes = format_num1((res.get("astar") or {}).get("nodes_generated", 0))
        return "error", (
            f"**A\\* dừng ở giới hạn sau {nodes} nút sinh ra mà chưa tìm xong.** "
            "Đây là lý do cần ABC: hãy chọn chế độ Tự động."
        )
    return "error", "**Không tìm được đơn gọi hợp lệ.**"


FULL_PCT = 97  # từ mức này trở lên thanh chuyển đỏ (docs/07 mục 4)
BAR_COLOR = "#E8A33D"  # màu nước dùng của demo
BAR_FULL_COLOR = "#C8243A"  # màu ớt của demo


def bar_pct(used: float, cap: float) -> float:
    """Phần trăm đã dùng, chặn ở 100; cap <= 0 thì coi là đầy (demo dòng 409)."""
    return min(100.0, used / cap * 100) if cap > 0 else 100.0


def bar_html(label: str, used_text: str, cap_text: str, pct: float) -> str:
    """Thanh tài nguyên vẽ bằng HTML vì st.progress không đổi màu được; đỏ khi pct >= FULL_PCT."""
    color = BAR_FULL_COLOR if pct >= FULL_PCT else BAR_COLOR
    return (
        '<div style="margin:6px 0 10px">'
        '<div style="display:flex;justify-content:space-between;gap:8px;font-size:.9em">'
        f"<span>{escape(label)}</span><b>{escape(used_text)} / {escape(cap_text)}</b></div>"
        '<div style="height:10px;border-radius:5px;background:rgba(128,128,128,.25);overflow:hidden;'
        'margin-top:3px">'
        f'<div style="height:100%;width:{pct:.1f}%;border-radius:5px;background:{color}"></div>'
        "</div></div>"
    )


def bars_html(inst: Instance, totals: dict) -> str:
    """Hai thanh: "Tiền (gồm nồi)" và "Sức ăn"."""
    money = bar_html(
        "Tiền (gồm nồi)", format_money(totals["cost"]), format_money(inst.budget),
        bar_pct(totals["cost"], inst.budget),
    )  # fmt: skip
    cap_g = sum(inst.appetites_g)
    grams = bar_html(
        "Sức ăn", format_grams(totals["grams"]), format_grams(cap_g), bar_pct(totals["grams"], cap_g)
    )
    return money + grams


def sorted_rows(P: Problem, levels_abs: dict[str, int]) -> list[tuple[DishLevels, int]]:
    """Các món có s > 0, theo thứ tự nhóm món (như lúc xuất hiện đầu tiên trong menu) rồi s giảm dần.

    So theo s (số nửa phần), không theo lượng; cùng nhóm cùng s thì giữ thứ tự menu (demo dòng 427).
    """
    cat_index: dict[str, int] = {}
    for x in P.dishes:
        cat_index.setdefault(x.dish.cat, len(cat_index))
    rows = [(x, levels_abs[x.dish.id]) for x in P.dishes if levels_abs.get(x.dish.id, 0) > 0]
    return sorted(rows, key=lambda row: (cat_index[row[0].dish.cat], -row[1]))


def pin_label(x: DishLevels) -> str | None:
    """Nhãn "ghim ≥ 1 phần" của món đang ghim (m > 0); không ghim thì None."""
    return f"ghim ≥ {format_qty(qty(x.dish, x.m))}" if x.m > 0 else None


def row_texts(x: DishLevels, s: int, r: float) -> dict[str, str]:
    """Chữ của một hàng món: tên, dòng phụ, Lượng, Tiền, Điểm (các hàm model chỉ để hiển thị)."""
    d = x.dish
    return {
        "name": d.name,
        "sub": f"{format_order_text(s, d.half)} · {format_grams(gram_of(d, s))}",
        "qty": format_num1(qty(d, s)),
        "cost": format_money(cost_of(d, s)),
        "score": format_score(value_of(d, s, x.V, r)),
    }


def pot_row_texts(
    pot_size: int, broth_ids: list[str], broths: dict[str, dict], pot_price: int
) -> dict[str, str]:
    """Dòng nồi đầu bảng: số ngăn, tên các vị của các ngăn đang dùng, tiền nồi."""
    names = [broths[b]["name"] for b in broth_ids[:pot_size]]
    return {"title": f"Nồi {pot_size} ngăn", "sub": ", ".join(names), "cost": format_money(pot_price)}


def happy_counts(
    members: list[dict], votes: dict[str, dict[str, int]], levels_abs: dict[str, int]
) -> list[tuple[str, int, int]]:
    """Mỗi người: (tên, số món mình thích có trong đơn, số món mình thích), theo thứ tự bàn.

    Món bị bỏ vẫn tính vào số món thích, như demo (dòng 433); người không thích món nào cho 0/0.
    """
    out = []
    for m in members:
        liked = [d for d, v in votes.get(m["name"], {}).items() if v > 0]
        got = sum(1 for d in liked if levels_abs.get(d, 0) > 0)
        out.append((m["name"], got, len(liked)))
    return out


def chip_html(index: int, name: str, got: int, liked: int) -> str:
    """Chip "Tên được/tổng" kèm vòng chữ cái đầu; được 0 món (kể cả 0/0) thì nền đỏ nhạt."""
    sad = got == 0
    color = COLORS[index % len(COLORS)]
    bg = "rgba(200,36,58,.18)" if sad else "rgba(128,128,128,.18)"
    border = "#C8243A" if sad else "rgba(128,128,128,.35)"
    return (
        f'<span style="display:inline-block;margin:0 6px 6px 0;padding:2px 10px 2px 3px;'
        f'border-radius:999px;background:{bg};border:1px solid {border};font-size:.9em">'
        '<span style="display:inline-block;width:1.6em;height:1.6em;line-height:1.6em;border-radius:50%;'
        f'text-align:center;color:#fff;font-size:.8em;margin-right:6px;background:{color}">'
        f"{escape(initial(name))}</span>{escape(name)} <b>{got}/{liked}</b></span>"
    )


def chips_html(members: list[dict], votes: dict[str, dict[str, int]], levels_abs: dict[str, int]) -> str:
    counts = happy_counts(members, votes, levels_abs)
    return "".join(chip_html(i, name, got, liked) for i, (name, got, liked) in enumerate(counts))


# ---- phiếu gọi món (giao diện #60): chỉ trình bày lại số đã có, không tính thêm gì ----


def stamp_text(res: dict) -> str | None:
    """Chữ con dấu trên phiếu theo status, cùng ý với dòng chứng nhận; chưa chứng nhận thì không đóng dấu."""
    status = res["status"]
    if status == "proved":
        return "Đã chứng minh"
    if status in ("bound", "bound_root"):
        return f"Đạt ≥ {format_pct(res['ratio'])}"
    return None


def receipt_head_html(n_people: int, stamp: str | None, proved: bool = True) -> str:
    """Đầu phiếu: tiêu đề, số người, con dấu (nếu có): xanh khi đã chứng minh, vàng khi mới có cận."""
    kind = "hdl-stamp" if proved else "hdl-stamp hdl-stamp-bound"
    seal = f'<div class="{kind}">{escape(stamp)}</div>' if stamp else ""
    return (
        '<div class="hdl-receipt-head">'
        '<div class="hdl-receipt-title">Phiếu gọi món</div>'
        f'<div class="hdl-receipt-meta">Bàn {n_people} người</div>{seal}</div>'
    )


def item_html(name: str, sub: str, label: str | None = None, change: str | None = None) -> str:
    """Ô tên của một dòng trên phiếu: tên (kèm dấu vừa đổi, nhãn ghim nếu có), dòng phụ nhỏ bên dưới."""
    pin = f'<span class="hdl-pin">{escape(label)}</span>' if label else ""
    return (
        f'<div class="hdl-item"><div class="hdl-item-name">{escape(name)}{theme.change_mark_html(change)}'
        f"{pin}</div>"
        f'<div class="hdl-item-sub">{escape(sub)}</div></div>'
    )


def cell_html(text: str, kind: str = "") -> str:
    """Một ô số trên phiếu, căn phải, chữ số cùng bề rộng."""
    return f'<div class="hdl-cell {kind}">{escape(text)}</div>'


def receipt_total_html(totals: dict) -> str:
    """Chân phiếu: tổng tiền gồm nồi và tiền mỗi người, số lấy từ order_totals."""
    return (
        '<div class="hdl-receipt-total">'
        f"<div><span>Tổng cộng (gồm nồi)</span><b>{format_money(totals['cost'])}</b></div>"
        '<div class="hdl-receipt-each">'
        f"<span>Mỗi người trả</span><b>{format_money(totals['per_head'])}</b></div>"
        "</div>"
    )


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


def _on_keep(dish_id: str, s: int) -> None:
    st.session_state["pins"][dish_id] = s  # mức tuyệt đối s, không phải phần thêm t


def _on_ban(dish_id: str) -> None:
    ss = st.session_state
    ss["bans"] = set(ss["bans"]) | {dish_id}
    ss["pins"].pop(dish_id, None)  # món đã bỏ thì không còn ghim (demo dòng 430)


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


TABLE_COLS = [3.4, 0.75, 1.25, 0.75, 0.55]
HELP_KEEP = "Chắc chắn gọi ít nhất từng này"  # docs/07 mục 2
HELP_BAN = "Không gọi món này"
HELP_ADD = "Ghim món ở mức cao hơn một bậc, dùng đúng cơ chế ghim"
BAN_NOTE = "Món này sẽ không được gọi."


def keep_label(d: Dish, s: int) -> str:
    """Chữ nút ghim mức hiện tại (leader đổi trong PR #63, thay "Giữ lượng này")."""
    return f"Ghim: luôn gọi ít nhất {format_qty(qty(d, s))}"


def add_label(d: Dish) -> str:
    """Chữ nút ghim thêm một bậc s + 1: nửa phần nếu món có nửa phần, không thì 1 phần."""
    return "Gọi thêm nửa phần" if d.half else "Gọi thêm 1 phần"


def _row(cells: list[str]):
    """Một dòng của phiếu: bốn ô HTML (món, lượng, tiền, điểm) và cột nút để trống hay có popover."""
    cols = st.columns(TABLE_COLS, vertical_alignment="center", gap="small")
    for col, html in zip(cols, cells, strict=False):
        col.markdown(html, unsafe_allow_html=True)
    return cols[4]


def _render_table(
    inst: Instance, P: Problem, res: dict, totals: dict, levels_abs: dict[str, int], broths: dict[str, dict],
    marks: dict[str, str] | None = None,
) -> None:
    """Đơn gọi như một tờ phiếu gọi món: đầu phiếu có con dấu, mỗi món một dòng gọn, chân phiếu có tổng.

    Nút ghim / "Bỏ ghim" / "Gọi thêm" / "Bỏ món" gộp vào một popover ở cuối dòng (leader chốt trong PR #63);
    khoá nút giữ nguyên như trước. marks: dấu dòng vừa đổi (theme.level_marks), rỗng khi không có gì đổi.
    """
    ss = st.session_state
    marks = marks or {}
    with st.container(key="order_receipt"):
        head = receipt_head_html(len(ss["members"]), stamp_text(res), res["status"] == "proved")
        st.markdown(head, unsafe_allow_html=True)
        _row([cell_html("Món", "hdl-th hdl-left"), cell_html("Lượng", "hdl-th"), cell_html("Tiền", "hdl-th"),
              cell_html("Điểm", "hdl-th")])  # fmt: skip
        pot = pot_row_texts(ss["pot_size"], ss["broths"], broths, inst.pot_price)
        _row([item_html(pot["title"], pot["sub"]), cell_html(""), cell_html(pot["cost"]), cell_html("")])
        for x, s in sorted_rows(P, levels_abs):
            dish_id = x.dish.id
            t = row_texts(x, s, inst.r)
            act = _row([
                item_html(t["name"], t["sub"], pin_label(x), marks.get(dish_id)), cell_html(t["qty"]),
                cell_html(t["cost"]), cell_html(t["score"], "hdl-score"),
            ])  # fmt: skip
            with act.popover("", icon=":material/more_horiz:", key=f"order_more_{dish_id}"):
                st.markdown(f"**{t['name']}** · {t['qty']} phần")
                if x.m > 0:
                    st.button("Bỏ ghim", key=f"order_unpin_{dish_id}", on_click=_on_unpin, args=(dish_id,),
                              width="stretch")  # fmt: skip
                else:
                    st.button(keep_label(x.dish, s), key=f"order_keep_{dish_id}", on_click=_on_keep,
                              args=(dish_id, s), help=HELP_KEEP, width="stretch")  # fmt: skip
                st.button(add_label(x.dish), key=f"order_add_{dish_id}", on_click=_on_keep,
                          args=(dish_id, s + 1), help=HELP_ADD, width="stretch")  # fmt: skip
                st.button("Bỏ món", key=f"order_ban_{dish_id}", on_click=_on_ban, args=(dish_id,),
                          help=HELP_BAN, width="stretch")  # fmt: skip
                st.caption(BAN_NOTE)
        names = {d.id: d.name for d in inst.dishes}
        note = theme.changes_note_html(marks, names)
        if note:
            st.markdown(note, unsafe_allow_html=True)
        st.markdown(receipt_total_html(totals), unsafe_allow_html=True)


def _render_unordered() -> None:
    """Tiêu đề thuộc khối 5, nội dung do app_ui/whatif.py (P7-C1) cung cấp qua render_unordered (chốt 47)."""
    render_unordered = getattr(whatif_ui, "render_unordered", None)
    with st.expander("Được thích nhưng chưa gọi", expanded=False):  # leader chốt trong PR #63
        if render_unordered is None:
            st.info("Đang làm (#32)")
        else:
            render_unordered()


def _render_metrics(texts: dict[str, str] | None) -> None:
    """Ba số lớn; vô nghiệm thì hiện dấu gạch (texts là None)."""
    dash = dict.fromkeys(("score", "per_head", "portions"), "–")
    texts = texts or dash
    c1, c2, c3 = st.columns(3)
    c1.metric("Tổng điểm", texts["score"])
    c2.metric("Mỗi người trả", texts["per_head"])
    c3.metric("Tổng số phần", texts["portions"])


def _render_cert(res: dict) -> None:
    kind, text = cert_message(res)
    getattr(st, kind)(text)


def render() -> None:
    """Khối 5: Đơn gọi đề xuất. Chủ khối: module D (P7-D3)."""
    ss = st.session_state
    st.subheader("Đơn gọi đề xuất")
    menu, broths = state.get_menu(), state.get_broths()
    if not menu or broths is None:
        st.info(state.PENDING_MSG)
        return
    inst = build_instance(ss, menu, broths)
    key = freeze_inputs(ss)
    fresh = ss.get("last_result") is None  # vừa mở app, nạp bàn mẫu hay đổi menu: không so với bàn cũ
    P, res = solve_cached(key, ss["mode"], inst)
    if res is None:
        # chốt 65: vẫn giữ inst để khối 8 vẽ được đường cong
        ss["last_result"] = {"inst": inst, "P": P, "res": None, "levels_abs": {}}
        theme.note_result(ss, key, None, None, fresh)
        _render_metrics(None)
        st.error(infeasible_message(P))
        _render_pins(menu)
        return
    levels_abs = {x.dish.id: x.m + t for x, t in zip(P.dishes, res["levels"], strict=True)}
    ss["last_result"] = {"inst": inst, "P": P, "res": res, "levels_abs": levels_abs}
    totals = order_totals(inst, P, res, levels_abs)
    # Giao diện #60 (UX): báo tổng điểm đổi ra sao và đánh dấu dòng vừa đổi; chỉ so số đã có, không giải lại
    toast = theme.note_result(ss, key, totals["score"], levels_abs, fresh)
    if toast:
        st.toast(toast)
    diff = ss.get(theme.DIFF_KEY)
    marks = theme.level_marks(diff["levels"], levels_abs) if diff else {}
    _render_metrics(totals_texts(totals))
    _render_cert(res)
    st.markdown(bars_html(inst, totals), unsafe_allow_html=True)
    _render_table(inst, P, res, totals, levels_abs, broths, marks)
    st.markdown("**Ai được ăn món mình thích**")
    st.markdown(chips_html(ss["members"], ss["votes"], levels_abs), unsafe_allow_html=True)
    _render_unordered()


def summary_parts(last_result: dict | None) -> tuple[dict[str, str] | None, str, str] | None:
    """(chữ ba số, nhãn chứng nhận, loại) của thanh tóm tắt dính; None khi khối 5 chưa chạy."""
    if last_result is None:
        return None
    res = last_result["res"]
    if res is None:
        return None, "Chưa có đơn hợp lệ", "bad"
    totals = order_totals(last_result["inst"], last_result["P"], res, last_result["levels_abs"])
    status = res["status"]
    kind = "ok" if status == "proved" else ("bound" if status in ("bound", "bound_root") else "bad")
    return totals_texts(totals), stamp_text(res) or "Chưa chứng nhận", kind


def render_summary() -> None:
    """Thanh tóm tắt dính đầu tab Chốt món (giao diện #60); app.py gọi sau render() nên số là của lần này."""
    parts = summary_parts(st.session_state.get("last_result"))
    if parts is not None:
        st.markdown(theme.summary_html(*parts), unsafe_allow_html=True)
