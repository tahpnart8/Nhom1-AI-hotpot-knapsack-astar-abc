"""Test vòng góp ý UX của leader trong PR #63 (issue #60): chỉ phần hiển thị, không đụng thuật toán.

Hàm thuần kiểm trực tiếp; luồng người dùng kiểm bằng AppTest trên app thật (bàn mẫu 10 người = 1.089).
"""

from pathlib import Path

from streamlit.testing.v1 import AppTest

from app_ui import theme
from app_ui.menu_vote import active_index, member_label, set_vote, vote_count
from app_ui.order import add_label, keep_label
from app_ui.table import people_chips_html, people_label
from app_ui.whatif import EMPTY_POINTS, empty_html
from hotpot.data import load_menu

APP = str(Path(__file__).resolve().parents[1] / "app.py")
MENU = {d.id: d for d in load_menu(Path(__file__).resolve().parents[1] / "data" / "menu_demo.csv")}


# ---- dải ba bước ----


def test_flow_step_follows_budget_then_votes():
    members = [{"name": "An"}, {"name": "Bình"}]
    votes = {"An": {"bo1": 2}, "Bình": {}}
    assert theme.flow_step(members, votes, money_ok=False) == (1, 1)  # ngân sách chưa đủ tiền nồi
    assert theme.flow_step(members, votes, money_ok=True) == (2, 1)  # Bình chưa chấm món nào
    votes["Bình"] = {"he1": 0, "bo2": 1}  # phiếu 0 không tính là đã chấm
    assert theme.flow_step(members, votes, money_ok=True) == (3, 0)


def test_flow_html_marks_current_step():
    html = theme.flow_html(2, 3)
    assert html.count("hdl-flow-step") == 3 and html.count("hdl-flow-arrow") == 2
    assert 'hdl-flow-done"><b>1</b>' in html
    assert 'hdl-flow-now" aria-current="step"><b>2</b>' in html
    assert "còn 3 người chưa chấm" in html and 'hdl-flow-next"><b>3</b>' in html
    assert "cả bàn đã chấm" in theme.flow_html(3, 0)


# ---- thanh tóm tắt và báo thay đổi ----


def test_summary_html_and_dash_when_no_result():
    texts = {"score": "1.089", "per_head": "298.800 đ", "portions": "26,5"}
    html = theme.summary_html(texts, "Đã chứng minh", "ok")
    assert "<b>1.089</b>" in html and "<b>298.800 đ</b>" in html and "hdl-sum-ok" in html
    empty = theme.summary_html(None, "Chưa có đơn hợp lệ", "bad")
    assert empty.count("<b>–</b>") == 3 and "hdl-sum-bad" in empty


def test_score_toast_text():
    assert theme.score_toast(1089, 1050.8) == "Tổng điểm 1.089 → 1.050,8 (−38,2)"
    assert theme.score_toast(1089, 1098.8) == "Tổng điểm 1.089 → 1.098,8 (+9,8)"
    assert theme.score_toast(295, 295.01) == "Tổng điểm vẫn là 295"


def test_note_result_diff_lifecycle():
    ss = {}
    assert theme.note_result(ss, "k1", 1089, {"bo1": 6}, fresh=True) is None and ss[theme.DIFF_KEY] is None
    assert theme.note_result(ss, "k1", 1089, {"bo1": 6}, fresh=False) is None  # chạy lại, đầu vào không đổi
    toast = theme.note_result(ss, "k2", 1098.8, {"bo1": 6, "bo2": 2}, fresh=False)
    assert toast == "Tổng điểm 1.089 → 1.098,8 (+9,8)"
    assert ss[theme.DIFF_KEY] == {"score": 1089, "levels": {"bo1": 6}}
    assert theme.note_result(ss, "k2", 1098.8, {"bo1": 6, "bo2": 2}, fresh=False) is None
    assert ss[theme.DIFF_KEY] is not None  # dấu còn nguyên khi chạy lại mà không đổi gì
    assert theme.note_result(ss, "k3", None, None, fresh=False) is None  # vô nghiệm: xoá dấu, không báo
    assert ss[theme.DIFF_KEY] is None
    assert theme.note_result(ss, "k4", 1000, {"bo1": 4}, fresh=False) is None  # sau vô nghiệm: không so


def test_level_marks_and_html():
    marks = theme.level_marks({"a": 2, "b": 4, "c": 1}, {"a": 3, "b": 2, "d": 1})
    assert marks == {"a": "up", "b": "down", "c": "gone", "d": "new"}
    assert "▲" in theme.change_mark_html("up") and "▼" in theme.change_mark_html("down")
    assert ">mới<" in theme.change_mark_html("new")
    assert theme.change_mark_html("gone") == "" and theme.change_mark_html(None) == ""
    note = theme.changes_note_html(marks, {"c": "Bạch tuộc mini"})
    assert "Vừa bớt khỏi đơn: Bạch tuộc mini." in note
    assert theme.changes_note_html({}, {}) == ""


# ---- khối 4, khối 1, popover, tab ngân sách ----


def test_vote_helpers():
    votes = {"An": {"bo1": 2}}
    set_vote(votes, "An", "bo2", 1)
    set_vote(votes, "An", "bo1", 0)  # về Không thì xoá khoá
    set_vote(votes, "Chi", "he1", 2)
    assert votes == {"An": {"bo2": 1}, "Chi": {"he1": 2}}
    assert vote_count(votes, "An") == 1 and vote_count(votes, "Bình") == 0
    assert member_label("An", 7) == "An · 7" and member_label("Bình", 0) == ":gray[Bình · 0]"


def test_active_index_ignores_stale_label():
    # #74: chấm thêm một món thì nhãn "An · 7" thành "An · 8"; Streamlit có thể trả lại nhãn cũ dạng chuỗi
    assert active_index(2, 0, 10) == 2
    assert active_index("An · 7", 3, 10) == 3
    assert active_index(None, 0, 10) == 0
    assert active_index(True, 4, 10) == 4  # bool không phải chỉ số
    assert active_index(12, 9, 10) == 9 and active_index(5, 9, 3) == 2  # ngoài khoảng: giữ người, kẹp cuối


def test_people_chips_escape_and_label():
    members = [{"name": "<b>An</b>", "appetite": "vua"}, {"name": "Bình", "appetite": "nhieu"}]
    html = people_chips_html(members)
    assert "&lt;b&gt;An&lt;/b&gt;" in html and "<b>An</b>" not in html
    assert html.count("hdl-person ") == 2 and "hdl-person-nhieu" in html
    assert people_label(10) == "10 người · sửa danh sách"


def test_popover_labels():
    bo1 = MENU["bo1"]  # có nửa phần
    assert keep_label(bo1, 6) == "Ghim: luôn gọi ít nhất 3 phần"
    assert add_label(bo1) == "Gọi thêm nửa phần"
    whole = next(d for d in MENU.values() if not d.half)
    assert add_label(whole) == "Gọi thêm 1 phần"


def test_whatif_empty_state():
    html = empty_html()
    assert "<svg" in html and html.count("<li>") == len(EMPTY_POINTS) == 3
    assert "\n\n" not in html  # st.markdown cắt HTML ở dòng trống


# ---- luồng người dùng trên app thật ----


def test_app_summary_bar_and_flow_strip():
    at = AppTest.from_file(APP).run(timeout=60)
    assert not at.exception
    html = "".join(m.value for m in at.markdown)
    assert 'class="hdl-sum"' in html and "<b>1.089</b>" in html  # mốc bàn 10 người
    assert 'aria-current="step"><b>3</b>' in html  # bàn mẫu: cả bàn đã chấm, đang ở bước xem phiếu
    assert 'class="hdl-chg ' not in html  # lần giải đầu: không có dấu thay đổi (CSS cũng chứa chữ hdl-chg)
    assert len(at.toast) == 0


def test_app_vote_change_shows_toast_and_marks():
    at = AppTest.from_file(APP).run(timeout=60)
    at.button_group(key="vote_bo2").set_value(2).run(timeout=60)  # An: Bò cuộn cao cấp lên Rất thích
    assert not at.exception
    assert len(at.toast) == 1 and at.toast[0].value.startswith("Tổng điểm 1.089 → ")
    html = "".join(m.value for m in at.markdown)
    assert 'class="hdl-chg hdl-chg-up"' in html and "So với trước lần đổi vừa rồi" in html
    at.radio(key="vote_active").set_value(1).run(timeout=60)  # đổi người đang chấm: đầu vào không đổi
    assert len(at.toast) == 0 and 'class="hdl-chg hdl-chg-up"' in "".join(m.value for m in at.markdown)


def test_app_popover_add_pins_next_level():
    at = AppTest.from_file(APP).run(timeout=60)
    s = at.session_state["last_result"]["levels_abs"]["bo3"]
    assert at.button(key="order_add_bo3").label == add_label(MENU["bo3"])
    assert at.button(key="order_keep_bo3").label == keep_label(MENU["bo3"], s)
    at.button(key="order_add_bo3").click().run(timeout=60)
    assert not at.exception
    assert at.session_state["pins"]["bo3"] == s + 1


def test_app_people_in_expander_and_whatif_empty():
    at = AppTest.from_file(APP).run(timeout=60)
    assert any(e.label == "10 người · sửa danh sách" for e in at.expander)
    assert at.text_input(key="table_name_0").value == "An"  # ô sửa tên vẫn còn, nằm trong expander
    html = "".join(m.value for m in at.markdown)
    assert 'class="hdl-people"' in html and 'class="hdl-empty"' in html  # tab ngân sách chưa vẽ đường cong
