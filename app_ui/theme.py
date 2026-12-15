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

from html import escape
from urllib.parse import quote

import streamlit as st

from app_ui import state
from app_ui.format import format_score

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

# Trải nghiệm dùng (leader góp ý UX trong PR #63): thanh tóm tắt dính, dải ba bước, đánh dấu dòng vừa đổi.
# Khoá session_state mới đều có tiền tố hdl_, không đụng khoá của docs/07 mục 5.
SUMMARY_KEY = "hdl_summary"  # khung thanh tóm tắt dính đầu tab Chốt món
SNAP_KEY = "hdl_snap"  # kết quả của lần giải gần nhất: {"key", "score", "levels"}
DIFF_KEY = "hdl_diff"  # kết quả trước lần đổi gần nhất: {"score", "levels"}, để đánh dấu dòng vừa đổi
FLOW_STEPS = ("Chọn bàn và ngân sách", "Từng người chấm món", "Xem phiếu gọi món")
# Ký hiệu chữ (không emoji) của dòng vừa đổi trên phiếu: (chữ hiện, lời giải thích khi rê chuột)
CHANGE_MARKS = {
    "up": ("▲", "gọi thêm so với trước"),
    "down": ("▼", "gọi bớt so với trước"),
    "new": ("mới", "món mới vào đơn"),
}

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
/* Cửa sổ nửa màn hình laptop: sidebar 300 px để trang chính còn chỗ; nội dung bước 1 vẫn không bị cắt chữ */
@media (max-width: 1100px) {
  [data-testid="stSidebar"][data-collapsed="false"] { width: 300px !important; min-width: 300px !important; }
  /* sidebar 300 px: mỗi vị nồi một dòng để tên vị dài (Xương hầm) không bị cắt */
  .st-key-hdl_step_2 [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {
    flex: 1 1 100% !important; min-width: 100% !important;
  }
}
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
.st-key-hdl_step_1 [class*="st-key-table_preset_"] button {
  min-height: 2.1rem; padding: 0.2rem 0.5rem; white-space: nowrap;
}
.st-key-hdl_step_1 [class*="st-key-table_preset_"] button p { font-size: 0.84rem; }
/* Hai nút bàn mẫu: cạnh nhau khi đủ chỗ, không thì mỗi nút một dòng (không cắt chữ) */
.st-key-hdl_step_1 [data-testid="stHorizontalBlock"]:has([class*="st-key-table_preset_"]) { flex-wrap: wrap; }
.st-key-hdl_step_1 [data-testid="stHorizontalBlock"]:has([class*="st-key-table_preset_"])
  > [data-testid="stColumn"] { flex: 1 1 8.6rem; width: auto; min-width: 8.6rem; }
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
.hdl-dish-who { margin-left: auto; line-height: 1; white-space: nowrap; }
/* Bình chọn ba mức hiện cùng lúc: Không (xám), Thích (đỏ nhạt), Rất thích (đỏ đặc) */
.st-key-hdl_card_menu [data-testid="stButtonGroup"] [role="radiogroup"] {
  display: flex; width: 100%; gap: 0; padding: 0.15rem; border-radius: 999px; background: var(--hdl-card);
  box-shadow: inset 0 0 0 1px var(--hdl-line-strong);
}
.st-key-hdl_card_menu [data-testid="stButtonGroup"] button {
  flex: 1 1 0; min-width: 0; min-height: 2rem; padding: 0.1rem 0.45rem; border: 0; border-radius: 999px;
  background: transparent; color: var(--hdl-muted); box-shadow: none;
}
.st-key-hdl_card_menu [data-testid="stButtonGroup"] button p {
  font-size: 0.82rem; font-weight: 700; white-space: nowrap;
}
.st-key-hdl_card_menu [data-testid="stButtonGroup"] button:hover { color: var(--hdl-chili); }
.st-key-hdl_card_menu [data-testid="stButtonGroup"] button[aria-checked="true"]:nth-child(1) {
  background: var(--hdl-line); color: inherit;
}
.st-key-hdl_card_menu [data-testid="stButtonGroup"] button[aria-checked="true"]:nth-child(2) {
  background: var(--hdl-chili-soft); color: var(--hdl-chili-ink);
  box-shadow: inset 0 0 0 1.5px var(--hdl-chili);
}
.st-key-hdl_card_menu [data-testid="stButtonGroup"] button[aria-checked="true"]:nth-child(3) {
  background: var(--hdl-chili); color: #FFFFFF;
}
/* Thẻ thực đơn hẹp (cửa sổ nửa màn hình, điện thoại): ô bình chọn xuống dòng dưới tên món */
@container (max-width: 560px) {
  .st-key-hdl_card_menu [data-testid="stHorizontalBlock"]:has([data-testid="stButtonGroup"]) {
    flex-wrap: wrap; row-gap: 0.4rem;
  }
  .st-key-hdl_card_menu [data-testid="stHorizontalBlock"]:has([data-testid="stButtonGroup"])
    > [data-testid="stColumn"] { flex: 1 1 100%; min-width: 100%; width: 100%; }
}
/* Người đang chấm: tên xám là chưa chấm món nào; khi được chọn thì chữ trắng như các tên khác */
.st-key-vote_active [data-testid="stRadioOption"][data-selected="true"] p span { color: #FFFFFF; }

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
/* Chỉ ô Tổng điểm của khối 5 màu ớt; các ô số khác (khối 7) giữ màu chữ thường */
.st-key-hdl_card_order [data-testid="stHorizontalBlock"]:has([data-testid="stMetric"])
  > [data-testid="stColumn"]:first-child [data-testid="stMetricValue"] { color: var(--hdl-chili); }

/* ---- Khối 7: sáu ô số là thông số kỹ thuật nên nền giấy, nhẹ hơn ba số của khối 5 ---- */
.st-key-hdl_card_internals [data-testid="stMetric"] {
  background: var(--hdl-paper); border-color: var(--hdl-line-strong);
}
.st-key-hdl_card_internals [data-testid="stMetricValue"] > div { font-size: clamp(1.05rem, 1.35vw, 1.45rem); }
/* Hai biểu đồ matplotlib (khối 7, khối 8) là ảnh nền trắng: bo góc để nằm gọn trong thẻ, kể cả nền tối,
   và không phóng quá 880 px khi đóng sidebar (img có max-width 100% viết sẵn nên chặn ở khung ngoài) */
[class*="st-key-hdl_card_"] [data-testid="stImageContainer"] { max-width: 880px; }
[class*="st-key-hdl_card_"] [data-testid="stImage"] img { border-radius: 12px; }
@container (max-width: 520px) {
  /* Điện thoại: sáu ô số thành sáu dòng gọn, nhãn bên trái, số bên phải */
  .st-key-hdl_card_internals [data-testid="stMetric"] { padding: 0.4rem 0.7rem; border-radius: 12px; }
  .st-key-hdl_card_internals [data-testid="stMetric"] > div {
    display: flex; align-items: baseline; justify-content: space-between; gap: 0.75rem;
  }
  .st-key-hdl_card_internals [data-testid="stHorizontalBlock"]:has([data-testid="stMetric"]) {
    row-gap: 0.45rem;
  }
}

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
/* Streamlit dưới 640 px ép mỗi cột rộng gần hết hàng; phiếu giữ các cột trên một hàng */
.st-key-order_receipt { container-type: inline-size; }
.st-key-order_receipt [data-testid="stHorizontalBlock"] { flex-wrap: nowrap; }
.st-key-order_receipt [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {
  min-width: 0; width: auto;
}
/* Phiếu hẹp (điện thoại): tên món một dòng, lượng, tiền, điểm và nút ... xuống dòng dưới, canh phải */
@container (max-width: 340px) {
  .st-key-order_receipt [data-testid="stHorizontalBlock"] { flex-wrap: wrap; row-gap: 0.1rem; }
  .st-key-order_receipt [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:nth-child(1) {
    flex: 1 1 100%;
  }
  .st-key-order_receipt [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:nth-child(2) {
    margin-left: auto;
  }
  .st-key-order_receipt .hdl-receipt-title { font-size: 1rem; letter-spacing: 0.04em; }
  .st-key-order_receipt .hdl-stamp { padding: 0.1rem 0.4rem; font-size: 0.62rem; }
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

/* ---- Đầu tab Chốt món: dải ba bước và thanh tóm tắt dính khi cuộn ---- */
.hdl-flow-box { container-type: inline-size; }
.hdl-flow { display: flex; flex-wrap: wrap; align-items: center; gap: 0.4rem 0.45rem; }
.hdl-flow-step {
  display: flex; align-items: center; gap: 0.5rem; padding: 0.28rem 0.85rem 0.28rem 0.32rem;
  border: 1px solid var(--hdl-line); border-radius: 999px; background: var(--hdl-card);
}
.hdl-flow-step b {
  flex: none; display: inline-flex; align-items: center; justify-content: center; width: 1.6rem;
  height: 1.6rem;
  border-radius: 50%; font-size: 0.8rem; background: var(--hdl-line); color: var(--hdl-muted);
}
.hdl-flow-step span { display: flex; flex-direction: column; font-size: 0.86rem; font-weight: 600;
  line-height: 1.2; }
.hdl-flow-step small { font-size: 0.72rem; font-weight: 500; color: var(--hdl-muted); }
.hdl-flow-done b { background: var(--hdl-good); color: #FFFFFF; }
.hdl-flow-now { border-color: var(--hdl-chili); background: var(--hdl-chili-soft); }
.hdl-flow-now b { background: var(--hdl-chili); color: #FFFFFF; }
.hdl-flow-now span { font-weight: 800; color: var(--hdl-chili-ink); }
.hdl-flow-next { opacity: 0.72; }
.hdl-flow-arrow { font-weight: 700; color: var(--hdl-muted); }
/* Dính ngay dưới thanh đầu trang của Streamlit (cao 3,75rem); nền cùng màu trang che phần cuộn bên dưới */
[data-testid="stLayoutWrapper"]:has(> .st-key-hdl_summary) {
  position: sticky; top: 3.75rem; z-index: 50; margin: -0.3rem 0 -0.2rem; padding: 0.3rem 0 0.2rem;
  background: light-dark(#FAF5F2, #141118);
}
.hdl-sum {
  display: flex; flex-wrap: wrap; align-items: center; gap: 0.35rem 1.4rem; padding: 0.5rem 0.95rem;
  border: 1px solid var(--hdl-line); border-radius: 16px; font-variant-numeric: tabular-nums;
  background: color-mix(in srgb, var(--hdl-card) 90%, transparent); backdrop-filter: blur(10px);
  box-shadow: 0 12px 26px -18px var(--hdl-shadow);
}
.hdl-sum-item { display: flex; flex-direction: column; line-height: 1.15; }
.hdl-sum-item small {
  font-size: 0.66rem; font-weight: 700; letter-spacing: 0.06em; text-transform: uppercase;
  color: var(--hdl-muted);
}
.hdl-sum-item b { font-size: 1.2rem; font-weight: 800; }
.hdl-sum-item:first-child b { color: var(--hdl-chili); }
.hdl-sum-cert {
  margin-left: auto; padding: 0.18rem 0.75rem; border-radius: 999px; font-size: 0.78rem; font-weight: 800;
  border: 1.5px solid currentColor; white-space: nowrap;
}
/* Trang chính hẹp (nửa màn hình, điện thoại): ba bước thành ba ô ngang, thanh tóm tắt gọn lại */
@container (max-width: 640px) {
  .hdl-flow { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 0.3rem; }
  .hdl-flow-arrow, .hdl-flow-step small { display: none; }
  .hdl-flow-step { gap: 0.35rem; padding: 0.25rem 0.45rem 0.25rem 0.25rem; border-radius: 14px; }
  .hdl-flow-step b { width: 1.35rem; height: 1.35rem; font-size: 0.72rem; }
  .hdl-flow-step span { font-size: 0.74rem; }
}
.st-key-hdl_summary { container-type: inline-size; }
@container (max-width: 480px) {
  .hdl-sum { gap: 0.3rem 0.85rem; padding: 0.4rem 0.7rem; border-radius: 14px; }
  .hdl-sum-item small { font-size: 0.6rem; }
  .hdl-sum-item b { font-size: 1rem; }
  .hdl-sum-cert { padding: 0.1rem 0.5rem; font-size: 0.7rem; }
}
.hdl-sum-ok { color: var(--hdl-good); background: color-mix(in srgb, var(--hdl-good) 12%, transparent); }
.hdl-sum-bound { color: var(--hdl-broth-ink); background: var(--hdl-broth-soft); }
.hdl-sum-bad { color: var(--hdl-chili); background: var(--hdl-chili-soft); }

/* Dòng vừa đổi trên phiếu: ▲ gọi thêm, ▼ gọi bớt, "mới" (chữ, không emoji), nền dòng tô nhẹ */
.hdl-chg {
  margin-left: 0.35rem; padding: 0 0.38rem; border-radius: 999px; font-size: 0.7rem; font-weight: 800;
  vertical-align: 0.08em; white-space: nowrap;
}
.hdl-chg-up, .hdl-chg-down { font-size: 0.8rem; }
.hdl-chg-up { color: var(--hdl-good); background: color-mix(in srgb, var(--hdl-good) 15%, transparent); }
.hdl-chg-down { color: var(--hdl-broth-ink); background: var(--hdl-broth-soft); }
.hdl-chg-new { color: #FFFFFF; background: var(--hdl-good); }
.st-key-order_receipt [data-testid="stHorizontalBlock"]:has(.hdl-chg-up),
.st-key-order_receipt [data-testid="stHorizontalBlock"]:has(.hdl-chg-new) {
  background: color-mix(in srgb, var(--hdl-good) 9%, transparent);
}
.st-key-order_receipt [data-testid="stHorizontalBlock"]:has(.hdl-chg-down) {
  background: color-mix(in srgb, var(--hdl-broth) 13%, transparent);
}
.hdl-chg-note { margin-top: 0.45rem; font-size: 0.76rem; line-height: 1.35; color: var(--hdl-muted); }

/* ---- Sidebar bước 1: chip tóm tắt người, danh sách gập trong expander ---- */
.hdl-people { display: flex; flex-wrap: wrap; gap: 0.28rem; }
.hdl-person {
  display: inline-flex; align-items: baseline; gap: 0.25rem; padding: 0.08rem 0.55rem; border-radius: 999px;
  border: 1px solid var(--hdl-line-strong); background: var(--hdl-paper); font-size: 0.8rem; font-weight: 600;
}
.hdl-person small { font-size: 0.7rem; font-weight: 500; color: var(--hdl-muted); }
.hdl-person-nhieu { border-color: color-mix(in srgb, var(--hdl-chili) 50%, transparent); }
.st-key-hdl_people [data-testid="stExpanderDetails"] { padding: 0.35rem 0.55rem 0.6rem; }
.st-key-hdl_people [data-testid="stExpanderDetails"] [data-testid="stVerticalBlock"] { gap: 0.35rem; }
.st-key-hdl_people [data-testid="stHorizontalBlock"]:has([class*="st-key-table_del_"])
  > [data-testid="stColumn"]:nth-child(1) { flex: 1 1 0; width: auto; min-width: 0; }
.st-key-hdl_people [data-testid="stHorizontalBlock"]:has([class*="st-key-table_del_"])
  > [data-testid="stColumn"]:nth-child(2) { flex: 0 0 6.7rem; width: 6.7rem; min-width: 0; }
.st-key-hdl_people [data-testid="stHorizontalBlock"]:has([class*="st-key-table_del_"])
  > [data-testid="stColumn"]:nth-child(3) { flex: 0 0 1.9rem; width: 1.9rem; min-width: 0; }
.st-key-hdl_people [data-testid="stHorizontalBlock"]:has(.st-key-table_add)
  > [data-testid="stColumn"]:nth-child(1) { flex: 1 1 0; width: auto; min-width: 0; }
.st-key-hdl_people [data-testid="stHorizontalBlock"]:has(.st-key-table_add)
  > [data-testid="stColumn"]:nth-child(2) { flex: 0 0 auto; width: auto; min-width: 0; }
.st-key-hdl_people .st-key-table_add button { padding: 0 0.75rem; white-space: nowrap; }
/* Nút xoá người: biểu tượng thùng rác nhóm tự vẽ (SVG làm mặt nạ, theo màu chữ); chữ "Xoá" vẫn là tên nút */
.st-key-hdl_step_1 [class*="st-key-table_del_"] button {
  width: 1.9rem; min-height: 2rem; padding: 0; justify-content: center;
}
.st-key-hdl_step_1 [class*="st-key-table_del_"] button > div {
  position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%);
}
.st-key-hdl_step_1 [class*="st-key-table_del_"] button::before {
  content: ""; flex: none; width: 1.05rem; height: 1.05rem; background: currentColor;
  -webkit-mask: url("__TRASH__") center / contain no-repeat;
  mask: url("__TRASH__") center / contain no-repeat;
}

/* ---- Khối 8: trạng thái trống có hình minh hoạ, nút chính màu đỏ ---- */
.hdl-empty {
  display: flex; flex-wrap: wrap; align-items: center; gap: 0.8rem 1.4rem; margin: 0.2rem 0 0.4rem;
  padding: 1rem 1.15rem; border: 1.5px dashed var(--hdl-line-strong); border-radius: 18px;
  background: var(--hdl-paper);
}
.hdl-empty-art { flex: 0 1 300px; width: 300px; max-width: 100%; height: auto; color: var(--hdl-muted); }
.hdl-empty-text { flex: 1 1 15rem; }
.hdl-empty-title {
  margin-bottom: 0.35rem; font-family: var(--hdl-serif); font-size: 1.2rem; font-weight: 700;
}
[data-testid="stMarkdownContainer"] .hdl-empty ul { margin: 0; padding-left: 1.1rem; }
[data-testid="stMarkdownContainer"] .hdl-empty li { margin: 0.18rem 0; font-size: 0.9rem; }
.st-key-whatif_draw button { min-height: 2.6rem; padding: 0.3rem 1.4rem; }

/* ---- Khối 6: bảng mức như tờ phiếu, dòng đang gọi tô màu, Điểm thêm là thanh xanh giảm dần ---- */
.hdl-levels-wrap {
  overflow-x: auto; margin: 0.3rem 0 0.5rem; border-radius: 6px; background: var(--hdl-paper);
  box-shadow: 0 0 0 1px var(--hdl-line), 0 14px 24px -22px var(--hdl-shadow);
}
[data-testid="stMarkdownContainer"] table.hdl-levels {
  width: 100%; margin: 0; border: 0; border-collapse: collapse; font-size: 0.86rem;
  font-variant-numeric: tabular-nums;
}
[data-testid="stMarkdownContainer"] .hdl-levels th {
  padding: 0.55rem 0.6rem 0.45rem; border: 0; border-bottom: 2px solid var(--hdl-line-strong);
  background: transparent; text-align: right; white-space: nowrap; font-size: 0.68rem; font-weight: 800;
  letter-spacing: 0.08em; text-transform: uppercase; color: var(--hdl-muted);
}
[data-testid="stMarkdownContainer"] .hdl-levels td {
  padding: 0.36rem 0.6rem; border: 0; border-bottom: 1px dashed var(--hdl-line-strong); text-align: right;
  white-space: nowrap;
}
[data-testid="stMarkdownContainer"] .hdl-levels tr:last-child td { border-bottom: 0; }
[data-testid="stMarkdownContainer"] .hdl-levels th:first-child,
[data-testid="stMarkdownContainer"] .hdl-levels td:first-child { text-align: center;
  color: var(--hdl-muted); }
[data-testid="stMarkdownContainer"] .hdl-levels th:nth-child(3),
[data-testid="stMarkdownContainer"] .hdl-levels td.hdl-lv-text { text-align: left; }
[data-testid="stMarkdownContainer"] .hdl-levels tr.hdl-lv-cur td {
  background: var(--hdl-chili-soft); font-weight: 700;
}
[data-testid="stMarkdownContainer"] .hdl-levels tr.hdl-lv-cur td:first-child {
  box-shadow: inset 4px 0 0 var(--hdl-chili); color: var(--hdl-chili-ink);
}
.hdl-lv-score { font-weight: 800; color: var(--hdl-chili); }
.hdl-lv-tag {
  margin-left: 0.35rem; padding: 0.02rem 0.45rem; border-radius: 999px; font-size: 0.68rem; font-weight: 800;
  background: var(--hdl-chili); color: #FFFFFF;
}
.hdl-gain { position: relative; display: inline-flex; justify-content: flex-end; width: 5.6rem; }
.hdl-gain i {
  position: absolute; left: 0; top: 50%; height: 1.1rem; transform: translateY(-50%); border-radius: 4px;
  background: color-mix(in srgb, var(--hdl-good) 24%, transparent);
}
.hdl-gain em { position: relative; padding: 0 0.3rem; font-style: normal; font-weight: 800;
  color: var(--hdl-good); }

/* Cửa sổ hẹp: hai cột của tab Chốt món xếp chồng */
@media (max-width: 1180px) {
  .st-key-hdl_tabs [data-testid="stHorizontalBlock"]:has(.st-key-hdl_card_menu) { flex-wrap: wrap; }
  .st-key-hdl_tabs [data-testid="stHorizontalBlock"]:has(.st-key-hdl_card_menu) > [data-testid="stColumn"] {
    flex: 1 1 100%; min-width: 100%;
  }
}
/* Ô xám lúc mở app là chỗ chờ của Streamlit khi trình duyệt tải mã từng loại widget (không do app chạy chậm:
   cả script chỉ mất 0,3 đến 0,8 giây); tô cùng tông giấy của app để đỡ chói */
[data-testid="stSkeleton"] { background: var(--hdl-line); border-radius: 12px; opacity: 0.6; }
/* Điện thoại: nút chấm món và nút ... của phiếu to hơn cho dễ bấm bằng ngón tay */
@media (max-width: 640px) {
  [class*="st-key-vote_"] button[data-variant="segmented_control"] { min-height: 2.5rem; }
  .st-key-order_receipt [data-testid="stPopoverButton"] { width: 2.4rem; height: 2.3rem; min-height: 2.3rem; }
  .st-key-order_receipt [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:nth-child(5) {
    flex-basis: 2.5rem;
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

# Thùng rác nhóm tự vẽ, làm mặt nạ CSS cho nút xoá người nên lấy màu theo chữ (không emoji, không ảnh ngoài)
TRASH_SVG = (
    "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 16 16' fill='none' stroke='black' "
    "stroke-width='1.5' stroke-linecap='round' stroke-linejoin='round'>"
    "<path d='M2.5 4h11M6.2 4V2.6h3.6V4M4 4l.8 9.4h6.4L12 4M6.8 6.6v4.6M9.2 6.6v4.6'/></svg>"
)
CSS = CSS.replace("__TRASH__", "data:image/svg+xml," + quote(TRASH_SVG))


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


# ---- dải ba bước ở đầu tab Chốt món ----


def flow_step(members: list[dict], votes: dict[str, dict[str, int]], money_ok: bool) -> tuple[int, int]:
    """(bước đang ở, số người chưa chấm món nào).

    Bước 1 khi ngân sách chưa đủ tiền nồi; bước 2 khi còn người chưa chấm món nào; còn lại là bước 3.
    """
    waiting = sum(1 for m in members if not any(v > 0 for v in votes.get(m["name"], {}).values()))
    if not money_ok:
        return 1, waiting
    return (2, waiting) if waiting else (3, 0)


def flow_html(step: int, waiting: int) -> str:
    """Dải "1 Chọn bàn và ngân sách → 2 Từng người chấm món → 3 Xem phiếu gọi món", bước đang ở tô đậm."""
    notes = (
        "ở thanh bên",
        f"còn {waiting} người chưa chấm" if waiting else "cả bàn đã chấm",
        "phiếu tự cập nhật sau mỗi lần chấm",
    )
    parts = []
    for i, (title, note) in enumerate(zip(FLOW_STEPS, notes, strict=True), start=1):
        kind = "hdl-flow-done" if i < step else ("hdl-flow-now" if i == step else "hdl-flow-next")
        if i > 1:
            parts.append('<span class="hdl-flow-arrow" aria-hidden="true">→</span>')
        current = ' aria-current="step"' if i == step else ""
        parts.append(
            f'<div class="hdl-flow-step {kind}"{current}><b>{i}</b>'
            f"<span>{title}<small>{escape(note)}</small></span></div>"
        )
    return (
        '<nav class="hdl-flow-box" aria-label="Các bước dùng app">'
        f'<div class="hdl-flow">{"".join(parts)}</div></nav>'
    )


def render_flow() -> None:
    """Vẽ dải ba bước theo trạng thái bàn hiện tại (chỉ đọc session_state, không tính lời giải)."""
    ss = st.session_state
    broths = state.get_broths()
    money_ok = True
    if broths is not None:
        prices = {b: v["price"] for b, v in broths.items()}
        money_ok = int(ss["budget"]) >= state.pot_price(ss["pot_size"], ss["broths"], prices)
    step, waiting = flow_step(ss["members"], ss["votes"], money_ok)
    st.markdown(flow_html(step, waiting), unsafe_allow_html=True)


# ---- thanh tóm tắt dính và đánh dấu thay đổi ----


def summary_html(texts: dict[str, str] | None, label: str, kind: str) -> str:
    """Thanh tóm tắt: Tổng điểm · Mỗi người trả · Tổng số phần · nhãn chứng nhận.

    texts là None khi vô nghiệm (hiện dấu gạch); kind là "ok" (đã chứng minh), "bound" (mới có cận)
    hoặc "bad" (chưa chứng nhận, vô nghiệm).
    """
    texts = texts or dict.fromkeys(("score", "per_head", "portions"), "–")
    items = (("Tổng điểm", texts["score"]), ("Mỗi người trả", texts["per_head"]),
             ("Tổng số phần", texts["portions"]))  # fmt: skip
    cells = "".join(
        f'<div class="hdl-sum-item"><small>{name}</small><b>{escape(value)}</b></div>'
        for name, value in items
    )
    return f'<div class="hdl-sum">{cells}<div class="hdl-sum-cert hdl-sum-{kind}">{escape(label)}</div></div>'


def score_toast(old: float, new: float) -> str:
    """Câu báo sau mỗi lần đổi: "Tổng điểm 1.089 → 1.050,8 (−38,2)"."""
    diff = new - old
    if abs(diff) < 0.05:  # dưới 0,05 thì cả hai số in ra như nhau
        return f"Tổng điểm vẫn là {format_score(new)}"
    sign = "+" if diff > 0 else "−"
    return f"Tổng điểm {format_score(old)} → {format_score(new)} ({sign}{format_score(abs(diff))})"


def note_result(ss, key: str, score: float | None, levels: dict[str, int] | None, fresh: bool) -> str | None:
    """Ghi kết quả của lần chạy này vào ss; trả câu báo (toast) khi đầu vào vừa đổi, không thì None.

    ss[DIFF_KEY] giữ kết quả trước lần đổi gần nhất, nên dấu ▲ ▼ còn nguyên khi app chạy lại mà đầu vào
    không đổi (đổi người đang chấm, mở tab). fresh là lần giải đầu sau khi mở app, nạp bàn mẫu hay đổi menu:
    không so với bàn cũ. Vô nghiệm (score None) thì xoá dấu, không báo.
    """
    snap = ss.get(SNAP_KEY)
    ss[SNAP_KEY] = {"key": key, "score": score, "levels": levels}
    if fresh or snap is None or score is None or snap["score"] is None:
        if fresh or snap is None or snap["key"] != key:
            ss[DIFF_KEY] = None
        return None
    if snap["key"] == key:
        return None
    ss[DIFF_KEY] = {"score": snap["score"], "levels": dict(snap["levels"])}
    return score_toast(snap["score"], score)


def level_marks(before: dict[str, int], now: dict[str, int]) -> dict[str, str]:
    """{id món: "up" | "down" | "new" | "gone"} so mức s trước và sau lần đổi; món không đổi thì không có."""
    marks = {}
    for dish_id in sorted(set(before) | set(now)):
        a, b = before.get(dish_id, 0), now.get(dish_id, 0)
        if a == b:
            continue
        if b == 0:
            marks[dish_id] = "gone"
        elif a == 0:
            marks[dish_id] = "new"
        else:
            marks[dish_id] = "up" if b > a else "down"
    return marks


def change_mark_html(kind: str | None) -> str:
    """Dấu ▲ / ▼ / mới cạnh tên món vừa đổi trên phiếu; kind None hay "gone" thì chuỗi rỗng."""
    if kind not in CHANGE_MARKS:
        return ""
    text, tip = CHANGE_MARKS[kind]
    return f'<span class="hdl-chg hdl-chg-{kind}" title="{tip}">{text}</span>'


def changes_note_html(marks: dict[str, str], names: dict[str, str]) -> str:
    """Chú thích dưới các món của phiếu: ý nghĩa dấu, món vừa bớt hẳn khỏi đơn. Không đổi gì thì rỗng."""
    if not marks:
        return ""
    gone = [names.get(d, d) for d, k in marks.items() if k == "gone"]
    tail = f" Vừa bớt khỏi đơn: {escape(', '.join(gone))}." if gone else ""
    return (
        '<div class="hdl-chg-note">So với trước lần đổi vừa rồi: <b>▲</b> gọi thêm, <b>▼</b> gọi bớt, '
        f"<b>mới</b> là món mới vào đơn.{tail}</div>"
    )
