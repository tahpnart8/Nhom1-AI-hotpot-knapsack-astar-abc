"""Test định dạng số kiểu Việt Nam và dòng tiền nồi của app (module D)."""

from app_ui.format import (
    format_grams,
    format_money,
    format_num1,
    format_order_text,
    format_pct,
    format_qty,
    format_score,
)


def test_format_money():
    assert format_money(2988000) == "2.988.000 đ"
    assert format_money(298250.0) == "298.250 đ"
    assert format_money(0) == "0 đ"


def test_format_qty():
    assert format_qty(2.5) == "2,5 phần"
    assert format_qty(26.5) == "26,5 phần"
    assert format_qty(1) == "1 phần"
    assert format_qty(0.25) == "0,3 phần"  # nửa lên, không phải nửa về chẵn


def test_format_grams():
    assert format_grams(4650) == "4.650 g"
    assert format_grams(1800.0) == "1.800 g"


def test_format_score():
    assert format_score(1089) == "1.089"
    assert format_score(1092.3) == "1.092,3"
    assert format_score(1074.6) == "1.074,6"
    assert format_score(295.0) == "295"
    assert format_score(1088.8) == "1.088,8"


def test_format_num1_and_pct():
    assert format_num1(0.25) == "0,3"
    assert format_pct(0.957) == "95,7%"
    assert format_pct(0.996) == "99,6%"
    assert format_pct(1) == "100,0%"


def test_format_order_text():
    assert format_order_text(5, True) == "2 phần + 1 nửa phần"
    assert format_order_text(1, True) == "1 nửa phần"
    assert format_order_text(6, True) == "3 phần"
    assert format_order_text(3, False) == "3 phần"


# ---- trạng thái chung và tiền nồi (app_ui/state.py) ----

PRICES = {"mala": 99000, "cachua": 89000, "nam": 89000, "xuong": 79000}


def test_pot_price_and_gram_capacity_ban_4():
    from app_ui.state import gram_capacity, pot_price

    members = [{"appetite": a} for a in ("vua", "nhieu", "it", "vua")]
    assert pot_price(2, ["mala", "cachua"], PRICES) == 188000
    assert gram_capacity(members) == 1800


def test_pot_price_ban_10_and_first_cells():
    from app_ui.state import gram_capacity, pot_price

    members = [{"appetite": a} for a in ["vua"] * 5 + ["nhieu"] * 3 + ["it"] * 2]
    assert pot_price(4, ["mala", "cachua", "nam", "xuong"], PRICES) == 356000
    assert gram_capacity(members) == 4650
    # chỉ tính các ngăn đầu
    assert pot_price(2, ["mala", "cachua", "nam", "xuong"], PRICES) == 188000


def test_extend_broths_adds_unused_in_file_order():
    from app_ui.state import extend_broths

    all_ids = list(PRICES)
    assert extend_broths(["mala", "cachua"], 4, all_ids) == ["mala", "cachua", "nam", "xuong"]
    assert extend_broths(["xuong", "mala"], 4, all_ids) == ["xuong", "mala", "cachua", "nam"]
    assert extend_broths(["mala", "cachua", "nam", "xuong"], 1, all_ids) == ["mala", "cachua", "nam", "xuong"]


def test_preset_state_converts_instance(monkeypatch):
    from app_ui import state
    from hotpot.data import Instance

    inst = Instance(
        dishes=[], appetites_g=[450, 600], budget=1_200_000, pot_price=188000,
        votes=[{"bo1": 2, "bo2": 0}, {"hs1": 1}],
        meta={"names": ["An", "Bình"], "pot_size": 2, "broths": ["mala", "cachua"]},
    )  # fmt: skip
    monkeypatch.setattr(state, "load_menu", lambda path: [])
    monkeypatch.setattr(state, "load_preset", lambda path, name, dishes: inst)
    got = state.preset_state("ban_4_nguoi")
    assert got["members"] == [{"name": "An", "appetite": "vua"}, {"name": "Bình", "appetite": "nhieu"}]
    assert got["votes"] == {"An": {"bo1": 2}, "Bình": {"hs1": 1}}
    assert (got["budget"], got["pot_size"], got["broths"]) == (1_200_000, 2, ["mala", "cachua"])


def test_preset_state_none_when_data_pending(monkeypatch):
    from app_ui import state

    def pending(*args):
        raise NotImplementedError

    monkeypatch.setattr(state, "load_menu", pending)
    assert state.preset_state("ban_10_nguoi") is None


# ---- app chạy được, đủ 9 khối đúng thứ tự ----

BLOCK_TITLES = [
    "Bàn ăn",
    "Ngân sách và nồi lẩu",
    "Cách xếp món",
    "Menu và bình chọn",
    "Đơn gọi đề xuất",
    "Một món được mã hoá thế nào",
    "Bên trong thuật toán",
    "Nếu đổi ngân sách thì sao?",
    "Mô hình đang chạy",
]


def test_app_runs():
    from pathlib import Path

    from streamlit.testing.v1 import AppTest

    at = AppTest.from_file(str(Path(__file__).resolve().parent.parent / "app.py")).run(timeout=30)
    assert not at.exception
    assert len(at.subheader) == 9
    # Bố cục #60 (leader chốt trong PR #63): khối 1, 2, 3 ở sidebar; trang chính theo thứ tự tab
    side = [s.value for s in at.sidebar.subheader]
    assert side[0].startswith("Bàn ăn")  # số người đổi theo việc #11 đã có hay chưa
    assert side[1:] == BLOCK_TITLES[1:3]
    main = [s.value for s in at.main.subheader]
    assert main == [BLOCK_TITLES[i] for i in (3, 4, 7, 6, 5, 8)]


# ---- khối 1 Bàn ăn ----


def test_member_helpers():
    from app_ui.table import add_member, default_new_name, delete_member, rename_member

    members = [{"name": "An", "appetite": "vua"}, {"name": "Bình", "appetite": "it"}]
    votes = {"An": {"bo1": 2}, "Bình": {}}
    assert default_new_name(members) == "Bạn 3"
    assert not rename_member(members, votes, 0, "  ")  # trống
    assert not rename_member(members, votes, 0, "Bình")  # trùng người khác
    assert rename_member(members, votes, 0, " Ân ")
    assert members[0]["name"] == "Ân" and votes["Ân"] == {"bo1": 2} and "An" not in votes
    assert add_member(members, votes, "") == "Bạn 3"
    assert add_member(members, votes, "Ân") == "Bạn 4"  # tên trùng thì tự đặt
    assert len(members) == 4 and votes["Bạn 4"] == {}
    assert delete_member(members, votes, 0) and "Ân" not in votes
    only = [{"name": "X", "appetite": "vua"}]
    assert not delete_member(only, {"X": {}}, 0)


def test_cannot_delete_last_member():
    from pathlib import Path

    from streamlit.testing.v1 import AppTest

    at = AppTest.from_file(str(Path(__file__).resolve().parent.parent / "app.py")).run(timeout=30)
    if len(at.session_state["members"]) > 1:  # đã có dữ liệu bàn mẫu: bàn mặc định chỉ để kiểm nút
        at.session_state["members"] = at.session_state["members"][:1]
        at.session_state["votes"] = {}
        at.run()
    assert at.button(key="table_del_0").disabled is True
    at.button(key="table_add").click().run()
    assert len(at.session_state["members"]) == 2
    assert at.button(key="table_del_0").disabled is False


def test_rename_in_app_rejects_duplicate_and_moves_votes():
    from pathlib import Path

    from streamlit.testing.v1 import AppTest

    at = AppTest.from_file(str(Path(__file__).resolve().parent.parent / "app.py")).run(timeout=30)
    at.session_state["members"] = [{"name": "An", "appetite": "vua"}, {"name": "Bình", "appetite": "it"}]
    at.session_state["votes"] = {"An": {"bo1": 2}, "Bình": {}}
    at.run()
    at.text_input(key="table_name_0").set_value("Bình").run()  # trùng: trả về tên cũ
    assert at.session_state["members"][0]["name"] == "An"
    assert at.text_input(key="table_name_0").value == "An"
    at.text_input(key="table_name_0").set_value("Ân").run()
    assert at.session_state["members"][0]["name"] == "Ân"
    assert at.session_state["votes"]["Ân"] == {"bo1": 2}
    assert not at.exception


# ---- khối 2 Ngân sách và nồi ----


def test_pot_line_ban_4():
    from app_ui.budget_pot import pot_line

    assert pot_line(188000, 1200000, 1800) == (
        "Tiền nồi 188.000 đ được trừ trước; còn 1.012.000 đ cho đồ nhúng. Sức ăn cả bàn: 1.800 g."
    )


def test_pot_line_ban_10_and_budget_below_pot():
    from app_ui.budget_pot import pot_line

    line = pot_line(356000, 3000000, 4650)
    assert "356.000 đ" in line and "2.644.000 đ" in line and "4.650 g" in line
    assert "còn 0 đ" in pot_line(188000, 100000, 1800)


def _app(monkeypatch):
    """AppTest với dữ liệu vị nồi giả, để test không phụ thuộc việc #11."""
    from pathlib import Path

    from streamlit.testing.v1 import AppTest

    from app_ui import state

    broths = {k: {"name": k, "price": p} for k, p in PRICES.items()}
    monkeypatch.setattr(state, "get_broths", lambda: broths)
    return AppTest.from_file(str(Path(__file__).resolve().parent.parent / "app.py"))


def test_app_pot_line_follows_pot_size(monkeypatch):
    at = _app(monkeypatch).run(timeout=30)
    ss = at.session_state
    appetites = ["vua"] * 5 + ["nhieu"] * 3 + ["it"] * 2
    ss["members"] = [{"name": f"P{i}", "appetite": a} for i, a in enumerate(appetites)]
    ss["votes"] = {m["name"]: {} for m in ss["members"]}
    ss["budget"], ss["pot_size"], ss["broths"] = 3_000_000, 4, ["mala", "cachua", "nam", "xuong"]
    ss["pot_budget"], ss["pot_size_select"] = 3_000_000, 4  # như apply_preset: widget lấy lại từ trạng thái
    at.run()
    captions = [c.value for c in at.caption]
    assert any(c.startswith("Tiền nồi 356.000 đ") and "2.644.000 đ" in c and "4.650 g" in c for c in captions)
    at.selectbox(key="pot_size_select").select(2).run()
    assert any(c.startswith("Tiền nồi 188.000 đ") for c in [c.value for c in at.caption])
    assert at.session_state["broths"] == ["mala", "cachua", "nam", "xuong"]  # giảm ngăn thì giữ phần dư
    assert not at.exception


def test_app_raising_pot_size_extends_broths(monkeypatch):
    at = _app(monkeypatch).run(timeout=30)  # mặc định: 2 ngăn, mala + cachua
    at.selectbox(key="pot_size_select").select(4).run()
    assert at.session_state["broths"] == ["mala", "cachua", "nam", "xuong"]
    assert any(c.startswith("Tiền nồi 356.000 đ") for c in [c.value for c in at.caption])


def test_app_preset_button_shows_pending_message(monkeypatch):
    from app_ui import state

    def pending(*args):
        raise NotImplementedError

    monkeypatch.setattr(state, "load_menu", pending)
    at = _app(monkeypatch).run(timeout=30)
    at.button(key="table_preset_4").click().run()
    assert any(i.value == "Đang chờ dữ liệu (#11)" for i in at.info)
    assert len(at.session_state["members"]) == 1  # không đổi gì


def test_app_pot_broths_padded_when_shorter_than_pot_size(monkeypatch):
    at = _app(monkeypatch).run(timeout=30)
    ss = at.session_state
    ss["pot_size"], ss["pot_size_select"], ss["broths"] = 4, 4, ["mala"]  # như đổi ngăn khi chưa có vị
    at.run()
    assert not at.exception
    assert at.session_state["broths"] == ["mala", "cachua", "nam", "xuong"]


def test_fee_note_only_for_real_menu(monkeypatch):
    from app_ui.budget_pot import FEE_NOTE

    at = _app(monkeypatch).run(timeout=30)
    assert FEE_NOTE not in [c.value for c in at.caption]
    at.session_state["menu_source"] = "that"
    at.run()
    assert FEE_NOTE in [c.value for c in at.caption]
