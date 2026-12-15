"""Giao diện chung của app AnhHaiđilẫu: CSS, khối thương hiệu, logo. Chủ: module C (P7-C2, issue #60).

Chỉ trang trí, không tính toán, không đổi chữ hay thông điệp của các khối (docs/07). CSS chỉ bám
`data-testid`, lớp `st-key-<key>` mà Streamlit gắn cho phần tử có key, và lớp `hdl-*` tự đặt; không dùng lớp
`st-emotion-cache-...` vì lớp này đổi theo phiên bản Streamlit. Màu lấy từ bản demo của nhóm
(reference/demo_chot_mon_lau.html). Logo nồi lẩu hai ngăn do nhóm tự vẽ bằng SVG, không dùng hình hay chữ
của quán thật (AGENTS.md mục 3 luật 11).

Chế độ sáng và tối: màu nền, chữ, màu nhấn đặt trong .streamlit/config.toml ([theme.light],
[theme.dark]). CSS ở đây đọc chế độ đang dùng qua `light-dark()`: khung `stApp` của Streamlit mang
`color-scheme` sáng hoặc tối.
"""

from __future__ import annotations

import streamlit as st

APP_NAME = "AnhHaiđilẫu"
TAGLINE = "Chốt món lẩu cho cả bàn"
INTRO = "Gọi món nào, mỗi món mấy phần, để vừa tiền, vừa no, và cả bàn được ăn món mình thích nhất."
CSS_ID = "hdl-theme"  # id của thẻ <style>, để ẩn ô chứa nó và để test đếm

# Bố cục leader chốt trong review PR #63: sidebar có khối 1, 2, 3; trang chính có bốn tab
MAIN_TABS = ["Chốt món", "Nếu đổi ngân sách", "Bên trong thuật toán", "Mô hình"]
TABS_KEY = "hdl_tabs"  # key của st.tabs chính, Streamlit gắn lớp st-key-hdl_tabs để CSS bám
CARD_KEY = "hdl_card_"  # tiền tố key của khung bọc mỗi khối ở trang chính (thẻ)
STEP_KEY = "hdl_step_"  # tiền tố key của khung bọc khối 1, 2, 3 ở sidebar (bước 1, 2, 3)
SIDE_TITLE = "Thiết lập bàn ăn"
SIDE_HINT = "Làm lần lượt bước 1, 2, 3. Đơn gọi ở trang chính tự cập nhật."

# Nồi lẩu hai ngăn nhìn nghiêng: ngăn cay đỏ, ngăn nước dùng vàng, hơi nước bốc lên. Một dòng, mở đầu bằng
# "<svg " để st.set_page_config nhận làm biểu tượng tab (Streamlit đổi chuỗi SVG thành data URI).
LOGO_SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" role="img" aria-label="Nồi lẩu hai ngăn">'
    '<path d="M21 15c-3-3.5 3-5.5 0-10M32 13c-3-3.5 3-5.5 0-10M43 15c-3-3.5 3-5.5 0-10" fill="none" '
    'stroke="#E8A33D" stroke-width="3" stroke-linecap="round"/>'
    '<rect x="1" y="27" width="11" height="7" rx="3.5" fill="#7A1626"/>'
    '<rect x="52" y="27" width="11" height="7" rx="3.5" fill="#7A1626"/>'
    '<path d="M8 25c0 19 10.5 31 24 31s24-12 24-31z" fill="#C8243A"/>'
    '<path d="M13 33c2 9 8 15 15 17" fill="none" stroke="#E2475B" stroke-width="3" stroke-linecap="round"/>'
    '<ellipse cx="32" cy="25" rx="25" ry="8.5" fill="#7A1626"/>'
    '<ellipse cx="32" cy="25" rx="21.5" ry="6.3" fill="#F2B65C"/>'
    '<path d="M32 18.7C25 21 39 29 32 31.3A21.5 6.3 0 0 1 32 18.7z" fill="#E4472F"/>'
    '<circle cx="23" cy="25" r="1.6" fill="#FFD9A8"/><circle cx="41" cy="23.6" r="1.4" fill="#FFF3DF"/>'
    '<circle cx="38" cy="27" r="1.2" fill="#FFF3DF"/>'
    "</svg>"
)

CSS = """
[data-testid="stApp"] {
  --hdl-chili: light-dark(#C8243A, #FF5A6E);
  --hdl-chili-ink: light-dark(#9E1A2E, #FF8F9D);
  --hdl-chili-soft: light-dark(#FBE6E9, #3A1F27);
  --hdl-broth: light-dark(#E8A33D, #F2B65C);
  --hdl-broth-soft: light-dark(#FCEFD6, #3A2E1C);
  --hdl-broth-ink: light-dark(#875600, #F6CD85);
  --hdl-good: light-dark(#2D7D52, #5FC58C);
  --hdl-card: light-dark(#FFFFFF, #1E1A23);
  --hdl-paper: light-dark(#FFFCF6, #221D27);
  --hdl-line: light-dark(#EFE5E0, #353039);
  --hdl-line-strong: light-dark(#DDCBC2, #4B4351);
  --hdl-muted: light-dark(#6B6470, #A8A1B1);
  --hdl-shadow: light-dark(rgba(122, 22, 38, 0.10), rgba(0, 0, 0, 0.45));
  --hdl-serif: "Source Serif", Georgia, serif;
}
[data-testid="stElementContainer"]:has(#hdl-theme) { display: none; }
/* Khối HTML tự vẽ (lớp hdl-*) không có thẻ <p>, nên bỏ lề âm Streamlit đặt cho ô markdown */
[data-testid="stMarkdownContainer"]:has(> [class^="hdl-"]) { margin-bottom: 0; }
[data-testid="stMainBlockContainer"] { padding: 3.6rem 2.25rem 4rem; }

/* ---- Khối thương hiệu: gọn, cao khoảng 90 px ---- */
.hdl-brand {
  position: relative; overflow: hidden; display: flex; align-items: center; gap: 0.95rem;
  min-height: 86px; box-sizing: border-box; padding: 0.7rem 1.3rem; border-radius: 20px; color: #FFFFFF;
  background:
    radial-gradient(90% 170% at 100% 0%, rgba(242, 182, 92, 0.40) 0%, rgba(242, 182, 92, 0) 50%),
    repeating-linear-gradient(135deg, rgba(255, 255, 255, 0.045) 0 12px, rgba(255, 255, 255, 0) 12px 24px),
    linear-gradient(135deg, #D63048 0%, #B41F35 55%, #861527 100%);
  box-shadow: 0 14px 30px -18px rgba(134, 21, 39, 0.7);
}
.hdl-brand::after {
  content: ""; position: absolute; right: -46px; top: -58px; width: 190px; height: 190px; border-radius: 50%;
  border: 22px solid rgba(255, 231, 209, 0.10); box-shadow: 0 0 0 26px rgba(255, 231, 209, 0.05);
}
.hdl-logo {
  flex: none; width: 58px; height: 58px; border-radius: 17px; background: #FFF6EE;
  display: flex; align-items: center; justify-content: center;
  box-shadow: 0 6px 14px -6px rgba(0, 0, 0, 0.35);
}
.hdl-logo svg { width: 46px; height: 46px; }
.hdl-name {
  font-size: 1.95rem; font-weight: 800; line-height: 1.05; letter-spacing: -0.02em; color: #FFFFFF;
}
.hdl-tagline { margin-top: 0.2rem; font-size: 0.98rem; font-weight: 600; color: #FFE7D1; }
[data-testid="stMarkdownContainer"] p.hdl-intro {
  margin: 0.55rem 0.2rem 0; color: var(--hdl-muted); font-size: 0.95rem;
}

/* ---- Tab chính: thanh viên thuốc, tab đang mở tô đỏ ớt ---- */
.st-key-hdl_tabs [role="tablist"]:not([role="tabpanel"] *) {
  width: fit-content; max-width: 100%; flex-wrap: wrap; gap: 0.3rem; padding: 0.32rem;
  margin: 0.15rem 0 0.95rem; background: var(--hdl-card); border: 1px solid var(--hdl-line);
  border-radius: 999px; box-shadow: 0 8px 20px -16px var(--hdl-shadow);
}
.st-key-hdl_tabs [role="tablist"]:not([role="tabpanel"] *) > [data-testid="stTab"] {
  height: auto; padding: 0.42rem 1.15rem; border-radius: 999px; transition: background 0.15s;
}
.st-key-hdl_tabs [role="tablist"]:not([role="tabpanel"] *) > [data-testid="stTab"] p {
  font-size: 0.98rem; font-weight: 700;
}
.st-key-hdl_tabs [role="tablist"]:not([role="tabpanel"] *) > [data-testid="stTab"]:hover {
  background: var(--hdl-chili-soft);
}
.st-key-hdl_tabs [role="tablist"]:not([role="tabpanel"] *) > [data-testid="stTab"][aria-selected="true"] {
  background: linear-gradient(135deg, #D63048, #B41F35);
}
.st-key-hdl_tabs [role="tablist"]:not([role="tabpanel"] *) > [data-testid="stTab"][aria-selected="true"] p {
  color: #FFFFFF;
}
.st-key-hdl_tabs .react-aria-SelectionIndicator { display: none; }

/* ---- Thẻ: mỗi khối ở trang chính nằm trong một khung có key hdl_card_* (app.py) ---- */
[data-testid="stVerticalBlock"][class*="st-key-hdl_card_"] {
  background: var(--hdl-card); border: 1px solid var(--hdl-line); border-radius: 20px;
  padding: 1.05rem 1.1rem 1.2rem; container-type: inline-size;
  box-shadow: 0 1px 2px var(--hdl-shadow), 0 12px 26px -20px var(--hdl-shadow);
}

/* Tiêu đề khối: chữ đậm, vạch đỏ ớt sang vàng nước dùng */
[data-testid="stHeading"] h3 {
  display: flex; align-items: center; gap: 0.55rem; font-weight: 800; letter-spacing: -0.01em;
}
[data-testid="stHeading"] h3::before {
  content: ""; flex: none; width: 0.4rem; height: 1.05em; border-radius: 99px;
  background: linear-gradient(180deg, var(--hdl-chili), var(--hdl-broth));
}

/* Nút chung: bo tròn, rê chuột thì viền đỏ */
[data-testid="stBaseButton-secondary"], [data-testid="stBaseButton-primary"],
[data-testid="stPopoverButton"] { border-radius: 999px; }
[data-testid="stBaseButton-primary"] { font-weight: 700; }
[data-testid="stBaseButton-secondary"]:hover:not(:disabled), [data-testid="stPopoverButton"]:hover {
  border-color: var(--hdl-chili); color: var(--hdl-chili);
}

/* ---- Sidebar: thiết lập theo ba bước, số bước vẽ bằng CSS ---- */
[data-testid="stSidebar"][data-collapsed="false"] { width: 360px !important; min-width: 360px !important; }
[data-testid="stSidebar"] { background: light-dark(#F6ECE7, #18141C); }
[data-testid="stSidebarUserContent"] { padding-top: 0.25rem; }
[data-testid="stSidebarUserContent"] > div > [data-testid="stVerticalBlock"] { gap: 0.8rem; }
.hdl-side-head { display: flex; align-items: center; gap: 0.7rem; margin-bottom: 0.15rem; }
.hdl-side-logo {
  flex: none; width: 44px; height: 44px; border-radius: 13px; background: #FFF6EE;
  display: flex; align-items: center; justify-content: center; box-shadow: 0 4px 10px -5px rgba(0, 0, 0, 0.3);
}
.hdl-side-logo svg { width: 34px; height: 34px; }
.hdl-side-title { font-weight: 800; font-size: 1.08rem; line-height: 1.2; }
.hdl-side-hint { font-size: 0.78rem; line-height: 1.3; color: var(--hdl-muted); }
[data-testid="stVerticalBlock"][class*="st-key-hdl_step_"] {
  gap: 0.55rem; padding: 0.8rem 0.8rem 0.9rem; background: var(--hdl-card); border: 1px solid var(--hdl-line);
  border-radius: 16px; box-shadow: 0 8px 18px -16px var(--hdl-shadow);
}
[class*="st-key-hdl_step_"] [data-testid="stHeading"] h3 {
  font-size: 1.08rem; padding: 0 0 0.35rem; gap: 0.5rem;
}
[class*="st-key-hdl_step_"] [data-testid="stHeading"] h3::before {
  width: 1.6rem; height: 1.6rem; border-radius: 50%; display: inline-flex; align-items: center;
  justify-content: center; font-size: 0.82rem; font-weight: 800; color: #FFFFFF;
  background: linear-gradient(135deg, #D63048, #E4472F);
}
.st-key-hdl_step_1 [data-testid="stHeading"] h3::before { content: "1"; }
.st-key-hdl_step_2 [data-testid="stHeading"] h3::before { content: "2"; }
.st-key-hdl_step_3 [data-testid="stHeading"] h3::before { content: "3"; }
/* Bước 1 trong sidebar hẹp: ô nhập thấp, chữ nhỏ, nút xoá dạng chữ */
.st-key-hdl_step_1 [data-testid="stHorizontalBlock"] { gap: 0.35rem; }
.st-key-hdl_step_1 [data-baseweb="input"], .st-key-hdl_step_1 [data-baseweb="select"] > div {
  min-height: 2.15rem; font-size: 0.88rem;
}
.st-key-hdl_step_1 input { padding-top: 0.3rem; padding-bottom: 0.3rem; }
.st-key-hdl_step_1 [class*="st-key-table_del_"] button {
  min-height: 2rem; padding: 0 0.15rem; font-size: 0.8rem; color: var(--hdl-muted);
}
.st-key-hdl_step_1 [class*="st-key-table_del_"] button:hover:not(:disabled) { color: var(--hdl-chili); }
.st-key-hdl_step_1 [class*="st-key-table_preset_"] button { min-height: 2.1rem; font-size: 0.85rem; }
/* Bước 2: vị các ngăn xếp hai cột để tên vị không bị cắt */
.st-key-hdl_step_2 [data-testid="stHorizontalBlock"] { flex-wrap: wrap; gap: 0.45rem; }
.st-key-hdl_step_2 [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {
  flex: 1 1 calc(50% - 0.45rem); min-width: calc(50% - 0.45rem);
}

/* ---- Khối 4 như một trang thực đơn ---- */
[data-testid="stVerticalBlock"].st-key-hdl_card_menu {
  background: var(--hdl-paper);
  box-shadow: inset 0 0 0 6px var(--hdl-paper), inset 0 0 0 7px var(--hdl-line-strong),
    0 1px 2px var(--hdl-shadow), 0 12px 26px -20px var(--hdl-shadow);
  padding: 1.25rem 1.3rem 1.35rem;
}
/* Người đang chấm: hàng viên thuốc, người đang chọn tô đỏ */
.st-key-vote_active [role="radiogroup"] { flex-wrap: wrap; gap: 0.35rem; }
.st-key-vote_active [data-testid="stRadioOption"] {
  margin: 0; padding: 0.18rem 0.75rem; border: 1px solid var(--hdl-line-strong); border-radius: 999px;
  background: var(--hdl-card); cursor: pointer;
}
.st-key-vote_active [data-testid="stRadioOption"] > div > div:first-child { display: none; }
.st-key-vote_active [data-testid="stRadioOption"] p { font-size: 0.88rem; font-weight: 600; }
.st-key-vote_active [data-testid="stRadioOption"]:hover { border-color: var(--hdl-chili); }
.st-key-vote_active [data-testid="stRadioOption"][data-selected="true"] {
  background: var(--hdl-chili); border-color: var(--hdl-chili);
}
.st-key-vote_active [data-testid="stRadioOption"][data-selected="true"] p { color: #FFFFFF; }
/* Nhóm món: tab như mục lục, mở được hết không phải cuộn ngang */
.st-key-hdl_card_menu [role="tablist"] {
  flex-wrap: wrap; gap: 0.3rem; padding-bottom: 0.2rem; border-bottom: 1px solid var(--hdl-line-strong);
}
.st-key-hdl_card_menu [data-testid="stTab"] {
  height: auto; padding: 0.22rem 0.75rem; border: 1px solid transparent; border-radius: 999px;
}
.st-key-hdl_card_menu [data-testid="stTab"] p { font-size: 0.88rem; font-weight: 600; }
.st-key-hdl_card_menu [data-testid="stTab"]:hover { border-color: var(--hdl-line-strong); }
.st-key-hdl_card_menu [data-testid="stTab"][aria-selected="true"] {
  background: var(--hdl-chili-soft); border-color: var(--hdl-chili);
}
.st-key-hdl_card_menu [data-testid="stTab"][aria-selected="true"] p {
  color: var(--hdl-chili-ink); font-weight: 700;
}
.st-key-hdl_card_menu [role="tabpanel"] [data-testid="stVerticalBlock"] { gap: 0.15rem; }
/* Đầu trang của nhóm món: chữ có chân, hai đường kẻ đôi hai bên */
.hdl-menu-cat {
  display: flex; align-items: center; gap: 0.7rem; margin: 0.35rem 0 0.45rem; font-family: var(--hdl-serif);
}
.hdl-menu-cat::before, .hdl-menu-cat::after {
  content: ""; flex: 1; height: 5px;
  border-top: 1px solid var(--hdl-line-strong); border-bottom: 1px solid var(--hdl-line-strong);
}
.hdl-menu-cat span { font-size: 1.4rem; font-weight: 700; font-style: italic; color: var(--hdl-chili-ink); }
.hdl-menu-cat small {
  font-family: sans-serif; font-size: 0.72rem; letter-spacing: 0.06em; color: var(--hdl-muted);
  text-transform: uppercase;
}
/* Mỗi món: tên, đường chấm, giá như thực đơn nhà hàng */
.st-key-hdl_card_menu [data-testid="stHorizontalBlock"]:has([class*="st-key-vote_"]) {
  gap: 0.6rem; padding: 0.55rem 0.4rem; border-bottom: 1px dashed var(--hdl-line-strong);
}
.st-key-hdl_card_menu [data-testid="stHorizontalBlock"]:has([class*="st-key-vote_"]):hover {
  background: var(--hdl-chili-soft); border-radius: 12px;
}
.hdl-dish-line { display: flex; align-items: baseline; gap: 0.35rem; }
.hdl-dish-name { font-weight: 700; font-size: 0.98rem; line-height: 1.25; }
.hdl-dots {
  flex: 1 1 1rem; min-width: 0.8rem; border-bottom: 2px dotted var(--hdl-line-strong);
  transform: translateY(-0.28em);
}
.hdl-dish-price {
  font-weight: 800; font-size: 0.95rem; color: var(--hdl-chili-ink); font-variant-numeric: tabular-nums;
  white-space: nowrap;
}
.hdl-dish-sub {
  display: flex; flex-wrap: wrap; align-items: center; gap: 0.4rem; margin-top: 0.15rem;
  font-size: 0.8rem; color: var(--hdl-muted);
}
.hdl-pill {
  padding: 0.02rem 0.5rem; border-radius: 999px; font-size: 0.72rem; font-weight: 700;
  background: var(--hdl-broth-soft); color: var(--hdl-broth-ink); white-space: nowrap;
}
.hdl-pill-off {
  background: transparent; border: 1px dashed var(--hdl-line-strong); color: var(--hdl-muted);
  font-weight: 500;
}
.hdl-pill-ban { background: var(--hdl-chili-soft); color: var(--hdl-chili-ink); }
.hdl-dish-banned .hdl-dish-name, .hdl-dish-banned .hdl-dish-price {
  opacity: 0.55; text-decoration: line-through;
}
.hdl-dish-who { margin-top: 0.3rem; line-height: 1; }
/* Nút bình chọn: Không (viền nhạt), Thích (nền đỏ nhạt), Rất thích (đỏ đặc) */
.st-key-hdl_card_menu [class*="st-key-vote_"] button {
  min-height: 2.15rem; padding: 0.25rem 0.55rem; border-radius: 999px; font-size: 0.86rem; font-weight: 700;
}
.st-key-hdl_card_menu [class*="st-key-vote_"] [data-testid="stBaseButton-tertiary"] {
  border: 1px solid var(--hdl-line-strong); background: var(--hdl-card); color: var(--hdl-muted);
}
.st-key-hdl_card_menu [class*="st-key-vote_"] [data-testid="stBaseButton-tertiary"]:hover {
  border-color: var(--hdl-chili); color: var(--hdl-chili);
}
.st-key-hdl_card_menu [class*="st-key-vote_"] [data-testid="stBaseButton-secondary"] {
  background: var(--hdl-chili-soft); border-color: var(--hdl-chili); color: var(--hdl-chili-ink);
}

/* ---- Khối 5: ba số dạng thẻ, đơn gọi như tờ phiếu gọi món ---- */
[data-testid="stMetric"] {
  background: var(--hdl-chili-soft); border: 1px solid color-mix(in srgb, var(--hdl-chili) 18%, transparent);
  border-radius: 16px; padding: 0.55rem 0.75rem;
}
[data-testid="stMetricLabel"] p {
  font-size: 0.72rem; font-weight: 700; letter-spacing: 0.06em; text-transform: uppercase;
  color: var(--hdl-muted);
}
[data-testid="stMetricValue"] { font-weight: 800; }
[data-testid="stMetricValue"] > div { font-size: clamp(1.1rem, 1.6vw, 1.85rem); }
[data-testid="stHorizontalBlock"]:has([data-testid="stMetric"])
  > [data-testid="stColumn"]:first-child [data-testid="stMetricValue"] { color: var(--hdl-chili); }

[data-testid="stVerticalBlock"].st-key-order_receipt {
  position: relative; gap: 0; margin: 0.35rem 0 0.9rem; padding: 0.95rem 1rem 1.05rem;
  background: var(--hdl-paper); border-radius: 6px 6px 0 0; font-variant-numeric: tabular-nums;
  box-shadow: 0 0 0 1px var(--hdl-line), 0 16px 26px -22px var(--hdl-shadow);
}
/* Mép dưới răng cưa như giấy xé */
[data-testid="stVerticalBlock"].st-key-order_receipt::after {
  content: ""; position: absolute; left: 0; right: 0; bottom: -9px; height: 10px;
  background:
    linear-gradient(-45deg, transparent 6px, var(--hdl-paper) 6.5px) 0 0 / 12px 10px repeat-x,
    linear-gradient(45deg, transparent 6px, var(--hdl-paper) 6.5px) 0 0 / 12px 10px repeat-x;
}
.st-key-order_receipt [data-testid="stHorizontalBlock"] {
  gap: 0.5rem; padding: 0.22rem 0.1rem; border-bottom: 1px dashed var(--hdl-line-strong);
}
.st-key-order_receipt [data-testid="stHorizontalBlock"]:hover { background: var(--hdl-chili-soft); }
.st-key-order_receipt [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:nth-child(1) {
  flex: 1 1 0; min-width: 0;
}
.st-key-order_receipt [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:nth-child(2) {
  flex: 0 0 2.6rem;
}
.st-key-order_receipt [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:nth-child(3) {
  flex: 0 0 5.7rem;
}
.st-key-order_receipt [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:nth-child(4) {
  flex: 0 0 2.6rem;
}
.st-key-order_receipt [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:nth-child(5) {
  flex: 0 0 2.1rem; align-items: flex-end;
}
.st-key-order_receipt [data-testid="stPopoverButton"] {
  min-height: 1.85rem; height: 1.85rem; width: 2rem; padding: 0; border-color: var(--hdl-line-strong);
  background: transparent;
}
.hdl-receipt-head {
  display: grid; grid-template-columns: 1fr auto; align-items: center; column-gap: 0.8rem;
  padding: 0 0 0.6rem; margin-bottom: 0.15rem; border-bottom: 2px solid var(--hdl-line-strong);
}
.hdl-receipt-title {
  font-family: var(--hdl-serif); font-size: 1.15rem; font-weight: 700; letter-spacing: 0.08em;
  text-transform: uppercase;
}
.hdl-receipt-meta { grid-column: 1; font-size: 0.78rem; color: var(--hdl-muted); }
.hdl-stamp {
  grid-column: 2; grid-row: 1 / span 2; transform: rotate(-7deg); padding: 0.15rem 0.6rem;
  border: 2.5px solid var(--hdl-good); border-radius: 8px; color: var(--hdl-good); font-size: 0.72rem;
  font-weight: 800; letter-spacing: 0.08em; text-transform: uppercase; opacity: 0.9;
  box-shadow: inset 0 0 0 2px color-mix(in srgb, var(--hdl-good) 22%, transparent);
}
.hdl-stamp-bound { border-color: var(--hdl-broth); color: var(--hdl-broth-ink);
  box-shadow: inset 0 0 0 2px color-mix(in srgb, var(--hdl-broth) 25%, transparent); }
.hdl-th {
  font-size: 0.68rem; font-weight: 800; letter-spacing: 0.08em; text-transform: uppercase;
  color: var(--hdl-muted);
}
.hdl-cell { text-align: right; white-space: nowrap; font-size: 0.9rem; }
.hdl-cell.hdl-th { font-size: 0.7rem; }
.hdl-left { text-align: left; }
.hdl-score { font-weight: 800; color: var(--hdl-chili); }
.hdl-item-name { font-weight: 700; font-size: 0.93rem; line-height: 1.25; }
.hdl-item-sub { font-size: 0.76rem; line-height: 1.2; color: var(--hdl-muted); }
.hdl-pin {
  margin-left: 0.4rem; padding: 0.02rem 0.45rem; border-radius: 999px; font-size: 0.7rem; font-weight: 700;
  background: var(--hdl-broth-soft); color: var(--hdl-broth-ink); white-space: nowrap;
}
.hdl-receipt-total { margin-top: 0.55rem; padding-top: 0.5rem; border-top: 2px solid var(--hdl-line-strong); }
.hdl-receipt-total > div { display: flex; justify-content: space-between; align-items: baseline; gap: 1rem; }
.hdl-receipt-total span { font-weight: 700; }
.hdl-receipt-total b { font-size: 1.2rem; font-weight: 800; }
.hdl-receipt-total .hdl-receipt-each { margin-top: 0.1rem; font-size: 0.85rem; color: var(--hdl-muted); }
.hdl-receipt-total .hdl-receipt-each span { font-weight: 500; }
.hdl-receipt-total .hdl-receipt-each b { font-size: 0.95rem; color: inherit; }

/* Mục chưa gọi (trong expander): mỗi món một dòng kẻ đứt, nút ghim nhỏ nằm ngang */
.st-key-whatif_unordered { gap: 0; }
.st-key-whatif_unordered [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"]) {
  padding: 0.3rem 0.2rem; border-bottom: 1px dashed var(--hdl-line-strong);
}
.st-key-whatif_unordered [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"]):hover {
  background: var(--hdl-chili-soft);
}
.st-key-whatif_unordered [data-testid="stHorizontalBlock"]:not(:has(> [data-testid="stColumn"])) {
  gap: 0.35rem;
}
.st-key-whatif_unordered button {
  min-height: 1.85rem; padding: 0.1rem 0.5rem; font-size: 0.8rem; white-space: nowrap;
}
.st-key-whatif_unordered button p { font-size: 0.8rem; }

/* Dòng chứng nhận: xanh khi đã chứng minh, vàng khi mới có cận, đỏ khi chưa giải xong hay vô nghiệm */
[data-testid="stAlertContainer"] { border-radius: 14px; }
[data-testid="stAlertContainer"]:has([data-testid="stAlertContentSuccess"]) {
  border-left: 6px solid var(--hdl-good); font-size: 1.02rem;
}
[data-testid="stAlertContainer"]:has([data-testid="stAlertContentWarning"]) {
  border-left: 6px solid var(--hdl-broth); font-size: 1.02rem;
}
[data-testid="stAlertContainer"]:has([data-testid="stAlertContentError"]) {
  border-left: 6px solid var(--hdl-chili); font-size: 1.02rem;
}

/* Bảng, khung mở rộng */
[data-testid="stDataFrame"] { border: 1px solid var(--hdl-line); border-radius: 14px; overflow: hidden; }
[data-testid="stExpander"] details { border-radius: 14px; border-color: var(--hdl-line-strong); }
[data-testid="stExpander"] summary p { font-weight: 700; }

/* Cửa sổ hẹp: hai cột của tab Chốt món xếp chồng */
@media (max-width: 1180px) {
  .st-key-hdl_tabs [data-testid="stHorizontalBlock"]:has(.st-key-hdl_card_menu) { flex-wrap: wrap; }
  .st-key-hdl_tabs [data-testid="stHorizontalBlock"]:has(.st-key-hdl_card_menu) > [data-testid="stColumn"] {
    flex: 1 1 100%; min-width: 100%;
  }
}
@media (max-width: 900px) {
  [data-testid="stMainBlockContainer"] { padding: 3.4rem 1rem 3rem; }
  .hdl-brand { padding: 0.65rem 1rem; gap: 0.8rem; border-radius: 16px; min-height: 76px; }
  .hdl-logo { width: 50px; height: 50px; border-radius: 14px; }
  .hdl-logo svg { width: 40px; height: 40px; }
  .hdl-name { font-size: 1.6rem; }
  [data-testid="stVerticalBlock"][class*="st-key-hdl_card_"] {
    padding: 0.85rem 0.8rem 1rem; border-radius: 16px;
  }
}
"""


def header_html() -> str:
    """HTML của khối thương hiệu: logo, tên app, phụ đề, rồi dòng giới thiệu cũ. Không có dòng trống.

    Trong st.markdown, một khối HTML kết thúc ở dòng trống đầu tiên, nên chuỗi phải liền một mạch.
    """
    return (
        '<div class="hdl-brand">'
        f'<div class="hdl-logo">{LOGO_SVG}</div>'
        "<div>"
        f'<div class="hdl-name" role="heading" aria-level="1">{APP_NAME}</div>'
        f'<div class="hdl-tagline">{TAGLINE}</div>'
        "</div>"
        "</div>"
        f'<p class="hdl-intro">{INTRO}</p>'
    )


def apply() -> None:
    """Chèn CSS của app. app.py gọi đúng một lần, ngay sau st.set_page_config, ở mọi lần chạy lại.

    Không dùng cờ trong session_state để chỉ chèn ở lần chạy đầu: Streamlit xoá mọi phần tử không được vẽ
    lại ở lần chạy sau, nên CSS sẽ mất ngay sau cú bấm đầu tiên. Ô chứa thẻ <style> bị ẩn, không chiếm chỗ.
    """
    st.markdown(f'<style id="{CSS_ID}">{CSS}</style>', unsafe_allow_html=True)


def render_header() -> None:
    """Khối thương hiệu ở đầu trang, thay cho st.title và st.caption cũ."""
    st.markdown(header_html(), unsafe_allow_html=True)


def sidebar_title_html() -> str:
    """Đầu sidebar: logo nhỏ, tên bước thiết lập, câu nhắc thứ tự thao tác."""
    return (
        '<div class="hdl-side-head">'
        f'<div class="hdl-side-logo">{LOGO_SVG}</div>'
        f'<div><div class="hdl-side-title">{SIDE_TITLE}</div>'
        f'<div class="hdl-side-hint">{SIDE_HINT}</div></div>'
        "</div>"
    )


def render_sidebar_title() -> None:
    st.markdown(sidebar_title_html(), unsafe_allow_html=True)
