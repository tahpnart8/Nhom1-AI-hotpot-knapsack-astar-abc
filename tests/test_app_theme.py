"""Test giao diện AnhHaiđilẫu (P7-C2, issue #60): app chạy được, mang tên mới, CSS không bị chèn lặp."""

import re
from pathlib import Path

import streamlit as st
from streamlit.testing.v1 import AppTest

import app_ui.theme as T

ROOT = Path(__file__).resolve().parents[1]


def _style_count(at: AppTest) -> int:
    return sum(f'id="{T.CSS_ID}"' in m.value for m in at.markdown)


def test_logo_la_svg_tu_ve_va_header_lien_mach():
    # st.set_page_config chỉ nhận chuỗi SVG làm biểu tượng tab khi chuỗi mở đầu bằng "<svg "
    assert re.match(r"^\s?<svg\s", T.LOGO_SVG)
    assert "<image" not in T.LOGO_SVG and "href" not in T.LOGO_SVG  # tự vẽ, không nhúng ảnh ngoài
    html = T.header_html()
    assert "\n\n" not in html  # dòng trống sẽ cắt khối HTML trong st.markdown
    assert T.APP_NAME in html and T.TAGLINE in html and T.INTRO in html


def test_css_chi_bam_selector_on_dinh():
    assert "st-emotion-cache" not in T.CSS
    assert "light-dark(" in T.CSS  # màu tự đổi theo chế độ sáng, tối


def test_app_mang_ten_anhhaidilau_va_css_chi_mot_lan(monkeypatch):
    seen = {}
    original = st.set_page_config

    def spy(*args, **kwargs):
        seen.update(kwargs)
        return original(*args, **kwargs)

    monkeypatch.setattr(st, "set_page_config", spy)
    at = AppTest.from_file(str(ROOT / "app.py")).run(timeout=60)
    assert not at.exception
    assert "AnhHaiđilẫu" in seen["page_title"]
    assert seen["page_icon"] == T.LOGO_SVG
    brand = [m.value for m in at.markdown if 'class="hdl-brand"' in m.value]
    assert len(brand) == 1 and T.APP_NAME in brand[0] and T.INTRO in brand[0]
    assert len(at.title) == 0  # st.title cũ đã thay bằng khối thương hiệu
    assert _style_count(at) == 1

    # Chạy lại như khi người dùng bấm một nút: CSS vẫn còn và vẫn chỉ một thẻ <style>
    at.run(timeout=60)
    assert not at.exception
    assert _style_count(at) == 1


# ---- Bố cục leader chốt trong review PR #63: sidebar ba bước, bốn tab chính ----


def test_bo_cuc_sidebar_ba_buoc_va_bon_tab():
    at = AppTest.from_file(str(ROOT / "app.py")).run(timeout=60)
    assert not at.exception
    side = [s.value for s in at.sidebar.subheader]
    assert len(side) == 3 and side[0].startswith("Bàn ăn")
    assert side[1:] == ["Ngân sách và nồi lẩu", "Cách xếp món"]
    assert [t.label for t in at.tabs if t.label in T.MAIN_TABS] == T.MAIN_TABS
    assert [m.value for m in at.sidebar.markdown if 'class="hdl-side-head"' in m.value]
    # mỗi khối của trang chính nằm trong khung có key, để CSS vẽ thẻ
    assert T.CARD_KEY.startswith("hdl_") and T.STEP_KEY.startswith("hdl_") and T.TABS_KEY.startswith("hdl_")
    for step in (1, 2, 3):
        assert f".st-key-{T.STEP_KEY}{step}" in T.CSS  # số bước vẽ bằng CSS
    # mục chưa gọi nằm trong expander đóng sẵn, khối 9 mở sẵn
    exp = {e.label: e.proto.expanded for e in at.expander}
    assert exp["Được thích nhưng chưa gọi"] is False
    assert exp["Xem công thức và cách app tìm đơn gọi"] is True


def test_phieu_goi_mon_va_the_mon_chi_trinh_bay():
    from app_ui.menu_vote import cat_title_html, dish_card_html
    from app_ui.order import item_html, receipt_head_html, receipt_total_html, stamp_text
    from hotpot.data import Dish

    assert stamp_text({"status": "proved"}) == "Đã chứng minh"
    assert stamp_text({"status": "bound", "ratio": 0.987}).startswith("Đạt ≥ ")
    assert stamp_text({"status": "timeout"}) is None
    head = receipt_head_html(10, "Đã chứng minh")
    assert "Bàn 10 người" in head and 'class="hdl-stamp"' in head
    assert "hdl-stamp-bound" in receipt_head_html(4, "Đạt ≥ 98,7%", proved=False)
    assert "hdl-stamp" not in receipt_head_html(4, None)
    # tên món đi qua escape, nhãn ghim giữ nguyên chữ của khối 5
    row = item_html("Bò <b>", "3 phần · 600 g", "ghim ≥ 0,5 phần")
    assert "Bò &lt;b&gt;" in row and "ghim ≥ 0,5 phần" in row
    total = receipt_total_html({"cost": 2988000, "per_head": 298800})
    assert "2.988.000 đ" in total and "298.800 đ" in total

    d = Dish("x", "Gân & bò", "Bò", 99000, 180.0, True, 54000)
    card = dish_card_html(d, banned=True)
    assert "Gân &amp; bò" in card and "99.000 đ" in card and "nửa phần 54.000 đ" in card
    assert "đã bỏ khỏi đơn" in card and "hdl-dish-banned" in card
    assert "\n\n" not in card and "\n\n" not in head
    assert "Bò" in cat_title_html("Bò", 4) and "4 món" in cat_title_html("Bò", 4)
