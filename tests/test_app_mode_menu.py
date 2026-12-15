"""Test khối 3 Cách xếp món và khối 4 Menu và bình chọn (module D, P7-D2)."""

from pathlib import Path

from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parent.parent / "app.py")


def test_mode_constants():
    from app_ui.mode import DECAYS, MODES, decay_label

    assert [code for code, _ in MODES] == ["auto", "astar", "abc"]
    assert dict(MODES)["astar"] == "Chính xác (A*)"
    assert DECAYS == [0.5, 0.6, 0.7, 0.8]
    assert decay_label(0.6) == "60%"
    assert decay_label(0.7) == "70%"  # dù 0.7 * 100 = 70.00000000000001


def test_default_mode_and_decay_in_app():
    at = AppTest.from_file(APP).run(timeout=30)
    assert not at.exception
    assert at.session_state["mode"] == "auto" and at.session_state["decay"] == 0.6
    assert at.radio(key="mode_select").value == "auto"
    assert at.selectbox(key="mode_decay").value == 0.6


def test_changing_mode_and_decay_updates_state_and_caption():
    at = AppTest.from_file(APP).run(timeout=30)
    at.radio(key="mode_select").set_value("abc").run()
    assert at.session_state["mode"] == "abc"
    assert any(c.value.startswith("Đàn ong ABC") for c in at.caption)
    at.selectbox(key="mode_decay").set_value(0.8).run()
    assert at.session_state["decay"] == 0.8
    assert not at.exception


# ---- khối 4: nhóm món, dòng giá, người đang chấm ----

CATS = ["Bò", "Heo", "Hải sản", "Viên & đậu hũ", "Rau & nấm", "Tinh bột", "Món lạ"]


def _cat_tabs(at) -> list[str]:
    """Tab nhóm món của khối 4, bỏ bốn tab chính của trang (bố cục #60)."""
    from app_ui.theme import MAIN_TABS

    return [t.label for t in at.tabs if t.label not in MAIN_TABS]


def test_dish_meta():
    from app_ui.menu_vote import dish_meta
    from app_ui.state import MENU_PATHS
    from hotpot.data import load_menu

    by_id = {d.id: d for d in load_menu(str(MENU_PATHS["demo"]))}
    assert dish_meta(by_id["bo1"]) == "169.000 đ · 200 g · nửa phần 93.000 đ"
    assert dish_meta(by_id["rn6"]) == "39.000 đ · 250 g · không có nửa phần"
    assert dish_meta(by_id["tb2"]) == "25.000 đ · 100 g · không có nửa phần"


def test_group_by_cat_demo():
    from app_ui.menu_vote import group_by_cat
    from app_ui.state import MENU_PATHS
    from hotpot.data import load_menu

    groups = group_by_cat(load_menu(str(MENU_PATHS["demo"])))
    assert [c for c, _ in groups] == CATS
    assert [len(ds) for _, ds in groups] == [4, 3, 6, 5, 8, 4, 4]


def test_group_by_cat_keeps_first_seen_order():
    from app_ui.menu_vote import group_by_cat
    from hotpot.data import Dish

    a = Dish("a", "A", "Z", 1, 1.0, False, 0)
    b = Dish("b", "B", "Y", 1, 1.0, False, 0)
    c = Dish("c", "C", "Z", 1, 1.0, False, 0)
    assert [(k, [d.id for d in ds]) for k, ds in group_by_cat([a, b, c])] == [("Z", ["a", "c"]), ("Y", ["b"])]


def test_app_menu_has_seven_tabs_and_active_member_switch():
    at = AppTest.from_file(APP).run(timeout=30)
    assert _cat_tabs(at) == CATS
    assert at.session_state["active_member"] == 0
    at.radio(key="vote_active").set_value(3).run()
    assert at.session_state["active_member"] == 3
    assert not at.exception


def test_active_member_clamped_after_delete():
    at = AppTest.from_file(APP).run(timeout=30)
    at.session_state["active_member"] = 99  # như vừa xoá người cuối
    at.run()
    assert at.session_state["active_member"] == len(at.session_state["members"]) - 1
    assert not at.exception


# ---- khối 4: vòng bình chọn, chữ cái đầu, người đã thích ----


def test_next_vote_cycle():
    from app_ui.menu_vote import next_vote

    assert [next_vote(v) for v in (0, 1, 2)] == [1, 2, 0]


def test_vote_zero_removes_key():
    from app_ui.menu_vote import cast_vote

    votes = {"An": {"bo1": 2}}
    assert cast_vote(votes, "An", "bo1") == 0
    assert "bo1" not in votes["An"]
    assert cast_vote(votes, "Mới", "bo1") == 1  # người chưa có khoá thì tự tạo
    assert votes["Mới"] == {"bo1": 1}


def test_initial():
    from app_ui.menu_vote import initial

    assert initial("Bình") == "B"
    assert initial("  an") == "A"
    assert initial("") == "?"
    assert initial("đức") == "Đ"


def test_voters_bo1_ban10():
    from app_ui.state import preset_state

    s = preset_state("ban_10_nguoi")
    from app_ui.menu_vote import voters

    got = [(n, v) for _, n, v in voters(s["members"], s["votes"], "bo1")]
    assert got == [("An", 2), ("Bình", 2), ("Giang", 1), ("Khoa", 2), ("Minh", 2), ("Nam", 1)]
    assert sum(v for _, v in got) == 10


def test_chips_html_escapes_name_and_opacity():
    from app_ui.menu_vote import voter_chips_html

    members = [{"name": "<b>x", "appetite": "vua"}, {"name": "Bình", "appetite": "it"}]
    html = voter_chips_html(members, {"<b>x": {"d": 1}, "Bình": {"d": 2}}, "d")
    assert "<b>x" not in html and "&lt;b&gt;x" in html
    assert "opacity:0.5" in html and "opacity:1" in html


def test_app_vote_control_sets_level_for_active_member():
    # Ô ba mức (leader góp ý UX trong PR #63): chọn thẳng Không / Thích / Rất thích, giá trị vẫn 0/1/2
    at = AppTest.from_file(APP).run(timeout=30)  # bàn 10 người, đang chấm cho An (bo1 = 2)
    assert at.button_group(key="vote_bo1").value == 2
    at.button_group(key="vote_bo1").set_value(0).run()
    assert "bo1" not in at.session_state["votes"]["An"] and at.button_group(key="vote_bo1").value == 0
    at.button_group(key="vote_bo1").set_value(1).run()
    assert at.session_state["votes"]["An"]["bo1"] == 1 and at.button_group(key="vote_bo1").value == 1
    at.radio(key="vote_active").set_value(2).run()  # Chi: chưa chấm bo1
    assert at.button_group(key="vote_bo1").value == 0
    assert not at.exception


# ---- nút chọn menu ở khối 1 (docs/12 chốt 74) ----


def test_menu_reset_values():
    from app_ui.table import menu_reset_values

    got = menu_reset_values([{"name": "An", "appetite": "vua"}, {"name": "Bình", "appetite": "it"}])
    assert got["votes"] == {"An": {}, "Bình": {}}
    assert got["pins"] == {} and got["bans"] == set() and got["last_result"] is None


def test_choosing_missing_real_menu_reverts_and_keeps_votes(monkeypatch):
    from app_ui import state

    monkeypatch.setitem(state.MENU_PATHS, "that", Path("/không/có/menu.csv"))
    at = AppTest.from_file(APP).run(timeout=30)
    at.radio(key="table_menu").set_value("that").run()
    assert at.session_state["menu_source"] == "demo"
    assert at.session_state["votes"]["An"]["bo1"] == 2  # chưa đổi gì
    assert at.radio(key="table_menu").value == "demo"
    assert not at.exception


def test_switching_menu_clears_votes_pins_bans(monkeypatch, tmp_path):
    from app_ui import state

    menu = tmp_path / "menu.csv"
    menu.write_text(
        "id,ten,nhom,gia_phan,gam_phan,co_nua_phan,gia_nua_phan\nx1,Món thử,Bò,100000,100,1,55000\n",
        encoding="utf-8",
    )
    monkeypatch.setitem(state.MENU_PATHS, "that", menu)
    at = AppTest.from_file(APP).run(timeout=30)
    at.session_state["pins"] = {"bo1": 2}
    at.session_state["bans"] = {"bo2"}
    at.run()
    at.radio(key="table_menu").set_value("that").run()
    ss = at.session_state
    assert ss["menu_source"] == "that"
    assert all(v == {} for v in ss["votes"].values())
    assert ss["pins"] == {} and ss["bans"] == set() and ss["active_member"] == 0
    assert _cat_tabs(at) == ["Bò"]  # menu mới có 1 nhóm
    assert not at.exception
