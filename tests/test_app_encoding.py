"""Test khối 6 Một món được mã hoá thế nào (module A, P7-A1, issue #30)."""

import dataclasses
import json
from pathlib import Path

import pytest

from app_ui.encoding import _level_table, _portion_text
from hotpot.data import load_menu, load_preset
from hotpot.model import build_problem

ROOT = Path(__file__).resolve().parent.parent
MENU = {d.id: d for d in load_menu(str(ROOT / "data" / "menu_demo.csv"))}
FIXTURE = json.loads((ROOT / "tests" / "fixtures" / "expected_demo.json").read_text(encoding="utf-8"))


def _table(preset: str, dish_id: str, cur: int | None = None, cap_money0: int | None = None):
    """Dựng bảng của một món ở bàn mẫu; cur mặc định lấy từ items của fixture (không gọi solver)."""
    inst = load_preset(str(ROOT / "data" / "presets_demo.json"), preset, list(MENU.values()))
    P = build_problem(inst)
    d = MENU[dish_id]
    V = next((x.V for x in P.dishes if x.dish.id == dish_id), 0)
    if cur is None:
        cur = {it["id"]: it["s"] for it in FIXTURE[preset]["items"]}.get(dish_id, 0)
    cap = P.cap_money0 if cap_money0 is None else cap_money0
    rows, S, show = _level_table(d, V, inst.r, cap, P.cap_gram0, cur)
    return rows, S, show, cur, V


def _col(rows, key):
    return [r[key] for r in rows]


def test_portion_text():
    bo1, tb2 = MENU["bo1"], MENU["tb2"]
    assert [_portion_text(bo1, s) for s in (0, 1, 2, 3, 5)] == [
        "không gọi",
        "1 nửa phần",
        "1 phần",
        "1 phần + 1 nửa phần",
        "2 phần + 1 nửa phần",
    ]
    assert _portion_text(tb2, 3) == "3 phần"
    assert _portion_text(tb2, 0) == "không gọi"


def test_level_table_bo1_ban_10():
    rows, S, show, cur, V = _table("ban_10_nguoi", "bo1")
    assert (cur, V, S, show) == (6, 100, 31, 8)
    assert len(rows) == 9
    assert _col(rows, "cost") == [0, 93000, 169000, 262000, 338000, 431000, 507000, 600000, 676000]
    assert _col(rows, "grams") == [0, 100, 200, 300, 400, 500, 600, 700, 800]
    assert _col(rows, "value") == pytest.approx([0, 50, 100, 130, 160, 178, 196, 206.8, 217.6], abs=1e-9)
    assert _col(rows, "gain")[0] is None
    assert _col(rows, "gain")[1:] == pytest.approx([50, 50, 30, 30, 18, 18, 10.8, 10.8], abs=1e-9)
    assert _col(rows, "qty")[:4] == [0.0, 0.5, 1.0, 1.5]


def test_level_table_tb2_ban_10():
    rows, S, show, cur, V = _table("ban_10_nguoi", "tb2")
    assert (cur, V, S, show) == (3, 50, 46, 8)
    assert _col(rows, "qty") == [float(s) for s in range(9)]
    assert rows[1]["cost"] == 25000
    expected = [50 * u for u in (0, 1, 1.6, 1.96, 2.176, 2.3056, 2.38336, 2.430016, 2.4580096)]
    assert _col(rows, "value") == pytest.approx(expected, abs=1e-9)


def test_level_table_bo1_ban_4():
    rows, S, show, cur, V = _table("ban_4_nguoi", "bo1")
    assert (cur, S) == (2, 11)
    assert _col(rows, "value") == pytest.approx([0, 25, 50, 65, 80, 89, 98, 103.4, 108.8], abs=1e-9)


def test_level_table_v0():
    rows, S, show, cur, V = _table("ban_4_nguoi", "rn3")
    assert (V, S, cur) == (0, 14, 0)
    assert all(r["value"] == 0 for r in rows)
    assert all(r["gain"] == 0 for r in rows[1:])


def test_level_table_show_rule():
    rows, S, show, _, _ = _table("ban_10_nguoi", "bo1", cur=10)
    assert (S, show, len(rows)) == (31, 12, 13)
    rows, S, show, _, _ = _table("ban_10_nguoi", "bo1", cap_money0=-38000)
    assert (S, show, len(rows)) == (0, 0, 1)


def _state_of(preset: str) -> dict:
    """Các khoá session_state của một bàn mẫu, như state.apply_preset đặt."""
    from app_ui.state import default_state, preset_state

    return {**default_state(), **preset_state(preset)}


def test_build_instance_from_state_ban_10():
    from app_ui.encoding import _build_instance
    from hotpot.data import load_broths

    broths = load_broths(str(ROOT / "data" / "broths_demo.csv"))
    inst = _build_instance(list(MENU.values()), broths, _state_of("ban_10_nguoi"))
    ref = load_preset(str(ROOT / "data" / "presets_demo.json"), "ban_10_nguoi", list(MENU.values()))
    assert (inst.budget, inst.pot_price, inst.r) == (3_000_000, 356_000, 0.6)
    assert inst.appetites_g == ref.appetites_g and sum(inst.appetites_g) == 4650
    assert inst.votes == ref.votes  # theo thứ tự members
    assert (inst.pins, inst.bans) == ({}, set())
    assert build_problem(inst).cap_money0 == 2_644_000


def test_build_instance_keeps_pins_bans_and_decay():
    from app_ui.encoding import _build_instance, _dish_votes
    from hotpot.data import load_broths

    ss = _state_of("ban_4_nguoi")
    ss.update(decay=0.8, pins={"bo1": 2}, bans={"he1"})
    inst = _build_instance(list(MENU.values()), load_broths(str(ROOT / "data" / "broths_demo.csv")), ss)
    assert (inst.r, inst.pins, inst.bans) == (0.8, {"bo1": 2}, {"he1"})
    P_all = build_problem(dataclasses.replace(inst, pins={}, bans=set()))  # món bị bỏ vẫn có V
    assert _dish_votes(P_all, "he1") > 0
    assert _dish_votes(P_all, "rn3") == 0


def test_highlight_marks_only_current_row():
    from app_ui.encoding import CUR_STYLE, _format_table, _highlight

    rows, *_ = _table("ban_10_nguoi", "bo1")
    df = _format_table(rows)
    assert list(df.columns) == ["s", "Lượng", "Cách gọi thật", "Tiền", "Gam", "Điểm", "Điểm thêm"]
    styled = _highlight(df, 6)._compute()
    marked = {i for (i, _), css in styled.ctx.items() if any(CUR_STYLE.split(":")[0] in c[0] for c in css)}
    assert marked == {6}
    assert df.loc[6, "Tiền"] == "507.000 đ" and df.loc[7, "Điểm thêm"] == "+10,8"
    assert df.loc[0, "Điểm thêm"] == "" and df.loc[7, "Điểm"] == "206,8"


# ---- ghi chú dưới bảng ----


def _note_of(preset: str, dish_id: str, cur: int | None = None) -> str:
    from app_ui.encoding import _note

    rows, S, show, _, V = _table(preset, dish_id, cur=cur)
    inst = load_preset(str(ROOT / "data" / "presets_demo.json"), preset, list(MENU.values()))
    P = build_problem(inst)
    return _note(MENU[dish_id], S, show, V, inst.r, P.cap_gram0)


def test_note_bo1_ban_10():
    assert _note_of("ban_10_nguoi", "bo1") == (
        "Bàn này cho phép tối đa s = 31 (15,5 phần), suy ra từ sức ăn 4.650 g và ngân sách; "
        "bảng chỉ hiện 9 mức đầu. Điểm bình chọn của món: 10 × 10 = 100. "
        'Cột "Điểm thêm" giảm dần: đó là lý do thuật toán không dồn tiền vào một món.'
    )


def test_note_dish_nobody_likes():
    note = _note_of("ban_4_nguoi", "rn3")
    assert note.startswith("Bàn này cho phép tối đa s = 14 (7 phần)")
    assert note.endswith("Chưa ai thích món này nên mọi mức đều 0 điểm.")


# ---- chạy khối bằng AppTest (chưa phải kiểm bằng mắt trên trình duyệt) ----


def _block_app():
    """Ứng dụng tối thiểu: khởi tạo trạng thái (bàn mẫu 10 người) rồi chỉ vẽ khối 6."""
    from app_ui import encoding, state

    state.init_state()
    encoding.render()


def _run():
    from streamlit.testing.v1 import AppTest

    return AppTest.from_function(_block_app, default_timeout=60).run()


def _levels(at) -> dict[str, list[str]]:
    """Đọc bảng mức HTML (giao diện #60) thành cột -> danh sách chữ trong ô, thay at.dataframe."""
    from html.parser import HTMLParser

    from app_ui.encoding import COLUMNS

    html = next(m.value for m in at.markdown if 'class="hdl-levels"' in m.value)

    class _Cells(HTMLParser):
        def __init__(self):
            super().__init__()
            self.rows, self.cell, self.skip = [], None, 0

        def handle_starttag(self, tag, attrs):
            if tag == "tr":
                self.rows.append([])
            elif tag in ("td", "th"):
                self.cell = ""
            elif tag == "span" and ("class", "hdl-lv-tag") in attrs:
                self.skip += 1  # nhãn "đang gọi" không thuộc chữ của ô

        def handle_endtag(self, tag):
            if tag in ("td", "th"):
                self.rows[-1].append(self.cell.strip())
                self.cell = None
            elif tag == "span" and self.skip:
                self.skip -= 1

        def handle_data(self, data):
            if self.cell is not None and not self.skip:
                self.cell += data

    parser = _Cells()
    parser.feed(html)
    head, *body = parser.rows
    assert head == list(COLUMNS)
    return {c: [row[i] for row in body] for i, c in enumerate(head)}


def test_apptest_default_shows_bo1_table():
    at = _run()
    assert not at.exception
    assert at.selectbox[0].value == "bo1"
    table = _levels(at)
    assert list(table) == ["s", "Lượng", "Cách gọi thật", "Tiền", "Gam", "Điểm", "Điểm thêm"]
    assert len(table["s"]) == 9
    assert table["Cách gọi thật"][:3] == ["không gọi", "1 nửa phần", "1 phần"]
    assert len(at.dataframe) == 0  # bảng HTML thay st.dataframe
    assert any(c.value.startswith("Bàn này cho phép tối đa s = 31 (15,5 phần)") for c in at.caption)


def test_apptest_pick_noodle_and_unliked_dish():
    at = _run()
    at.selectbox[0].set_value("tb2").run()
    assert not at.exception
    assert _levels(at)["Lượng"][:4] == ["0", "1", "2", "3"]
    at.selectbox[0].set_value("rn3").run()  # món ít người thích: bảng vẫn dựng được
    assert not at.exception
    assert len(_levels(at)["s"]) >= 1


def test_apptest_decay_changes_score_column():
    at = _run()
    before = _levels(at)["Điểm"]
    at.session_state["decay"] = 0.8
    at.run()
    assert not at.exception
    assert _levels(at)["Điểm"] != before


def test_apptest_pins_bans_and_last_result_do_not_break():
    at = _run()
    at.session_state["pins"] = {"bo1": 4}
    at.session_state["bans"] = {"he1"}
    at.session_state["last_result"] = {"levels_abs": {"bo1": 6}}
    at.run()
    assert not at.exception
    at.selectbox[0].set_value("he1").run()  # món bị Bỏ món vẫn xem được, dùng V thật
    assert not at.exception
    assert len(_levels(at)["s"]) == 9


def test_apptest_pending_when_broths_missing(monkeypatch):
    from app_ui import state

    monkeypatch.setattr(state, "get_broths", lambda: None)
    at = _run()
    assert not at.exception
    assert any("Đang chờ dữ liệu (#11)" in i.value for i in at.info)
    assert not any('class="hdl-levels"' in m.value for m in at.markdown)
