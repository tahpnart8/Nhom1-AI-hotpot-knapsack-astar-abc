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
