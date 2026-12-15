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
    assert [t.label for t in at.tabs] == CATS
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
