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
