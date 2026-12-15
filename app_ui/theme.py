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
  --hdl-chili-soft: light-dark(#FBE6E9, #3A1F27);
  --hdl-broth: light-dark(#E8A33D, #F2B65C);
  --hdl-good: light-dark(#2D7D52, #5FC58C);
  --hdl-card: light-dark(#FFFFFF, #1E1A23);
  --hdl-line: light-dark(#EFE5E0, #353039);
  --hdl-muted: light-dark(#6B6470, #A8A1B1);
  --hdl-shadow: light-dark(rgba(122, 22, 38, 0.10), rgba(0, 0, 0, 0.45));
}
[data-testid="stElementContainer"]:has(#hdl-theme) { display: none; }

/* Khối thương hiệu */
.hdl-brand {
  display: flex; align-items: center; gap: 1.1rem; padding: 1.05rem 1.4rem; border-radius: 20px;
  color: #FFFFFF;
  background:
    radial-gradient(110% 160% at 100% 0%, rgba(242, 182, 92, 0.38) 0%, rgba(242, 182, 92, 0) 48%),
    linear-gradient(135deg, #D63048 0%, #B41F35 55%, #861527 100%);
  box-shadow: 0 14px 30px -16px rgba(134, 21, 39, 0.65);
}
.hdl-logo {
  flex: none; width: 66px; height: 66px; border-radius: 18px; background: #FFF6EE;
  display: flex; align-items: center; justify-content: center;
  box-shadow: 0 6px 14px -6px rgba(0, 0, 0, 0.35);
}
.hdl-logo svg { width: 52px; height: 52px; }
.hdl-name {
  font-size: 2.35rem; font-weight: 800; line-height: 1.05; letter-spacing: -0.02em; color: #FFFFFF;
}
.hdl-tagline { margin-top: 0.25rem; font-size: 1.02rem; font-weight: 600; color: #FFE7D1; }
[data-testid="stMarkdownContainer"] p.hdl-intro {
  margin: 0.85rem 0.25rem 0.3rem; color: var(--hdl-muted); font-size: 0.97rem;
}

/* Các khối trên cùng một hàng thành thẻ: chỉ cột cấp ngoài cùng, không đụng cột lồng bên trong khối */
[data-testid="stMainBlockContainer"] > [data-testid="stVerticalBlock"]
  > [data-testid="stHorizontalBlock"] > [data-testid="stColumn"],
[data-testid="stMainBlockContainer"] > [data-testid="stVerticalBlock"]
  > * > [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {
  background: var(--hdl-card); border: 1px solid var(--hdl-line); border-radius: 18px;
  padding: 1rem 0.8rem 1.1rem; container-type: inline-size; align-self: flex-start;
  box-shadow: 0 1px 2px var(--hdl-shadow), 0 10px 24px -18px var(--hdl-shadow);
}

/* Tiêu đề khối: chữ đậm, vạch đỏ ớt sang vàng nước dùng */
[data-testid="stHeading"] h3 {
  display: flex; align-items: center; gap: 0.55rem; font-weight: 800; letter-spacing: -0.01em;
}
[data-testid="stHeading"] h3::before {
  content: ""; flex: none; width: 0.4rem; height: 1.05em; border-radius: 99px;
  background: linear-gradient(180deg, var(--hdl-chili), var(--hdl-broth));
}

/* Nút: bo tròn, rê chuột thì viền đỏ */
[data-testid="stBaseButton-secondary"], [data-testid="stBaseButton-primary"] { border-radius: 999px; }
[data-testid="stBaseButton-primary"] { font-weight: 700; }
[data-testid="stBaseButton-secondary"]:hover:not(:disabled) {
  border-color: var(--hdl-chili); color: var(--hdl-chili);
}
@container (min-width: 560px) {
  [class*="st-key-vote_"] [data-testid="stBaseButton-secondary"] { min-width: 6.4rem; }
}
/* Trong thẻ, các cột lồng sát nhau hơn và nút hẹp bớt lề, để thẻ có viền mà chữ không bị cắt */
[data-testid="stColumn"] [data-testid="stHorizontalBlock"] { gap: 0.6rem; }
[data-testid="stColumn"] [data-testid="stColumn"] [data-testid="stBaseButton-secondary"] {
  padding-left: 0.6rem; padding-right: 0.6rem;
}

/* Hàng trong bảng đơn gọi, menu bình chọn, mục chưa gọi: kẻ dòng, rê chuột thì tô nhạt */
[data-testid="stColumn"] [data-testid="stHorizontalBlock"]:has([class*="st-key-order_ban_"]),
[data-testid="stColumn"] [data-testid="stHorizontalBlock"]:has([class*="st-key-vote_"]),
[data-testid="stColumn"] [data-testid="stHorizontalBlock"]:has([class*="st-key-whatif_"]) {
  padding: 0.3rem 0.35rem; border-bottom: 1px solid var(--hdl-line); border-radius: 10px;
}
[data-testid="stColumn"] [data-testid="stHorizontalBlock"]:has([class*="st-key-order_ban_"]):hover,
[data-testid="stColumn"] [data-testid="stHorizontalBlock"]:has([class*="st-key-vote_"]):hover,
[data-testid="stColumn"] [data-testid="stHorizontalBlock"]:has([class*="st-key-whatif_"]):hover {
  background: var(--hdl-chili-soft);
}

/* Bảng đơn gọi là hàng 5 cột duy nhất trong app (món, lượng, tiền, điểm, nút). Khi thẻ đủ rộng, cột số và cột
   nút có bề rộng cố định để số tiền không xuống dòng và nút "Giữ lượng này" không bị cắt; thẻ hẹp thì giữ
   tỉ lệ cột gốc của khối 5. */
@container (min-width: 380px) {
  [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"]:nth-child(5):last-child) { gap: 0.45rem; }
  [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"]:nth-child(5):last-child)
    > [data-testid="stColumn"]:nth-child(1) { flex: 1 1 0; min-width: 0; }
  [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"]:nth-child(5):last-child)
    > [data-testid="stColumn"]:nth-child(2) { flex: 0 0 2.9rem; }
  [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"]:nth-child(5):last-child)
    > [data-testid="stColumn"]:nth-child(3) { flex: 0 0 4.4rem; }
  [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"]:nth-child(5):last-child)
    > [data-testid="stColumn"]:nth-child(4) { flex: 0 0 2.7rem; }
  [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"]:nth-child(5):last-child)
    > [data-testid="stColumn"]:nth-child(5) { flex: 0 0 6.7rem; }
}
/* Thẻ hẹp (điện thoại, hoặc cửa sổ vừa vừa): tên món một dòng riêng, số và nút xuống dòng dưới */
@container (max-width: 379.98px) {
  [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"]:nth-child(5):last-child) {
    flex-wrap: wrap; gap: 0.2rem 0.7rem;
  }
  [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"]:nth-child(5):last-child)
    > [data-testid="stColumn"] { flex: 0 0 auto; width: auto; min-width: 2.4rem; }
  [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"]:nth-child(5):last-child)
    > [data-testid="stColumn"]:nth-child(1) { flex: 1 1 100%; }
  [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"]:nth-child(5):last-child)
    > [data-testid="stColumn"]:nth-child(5) > [data-testid="stVerticalBlock"] {
    flex-direction: row; flex-wrap: wrap; gap: 0.4rem;
  }
}

/* Ba số của đơn gọi: ô số, số đầu (tổng điểm) màu đỏ ớt; chữ nhỏ lại để không bị cắt */
[data-testid="stMetric"] {
  background: var(--hdl-chili-soft); border-radius: 14px; padding: 0.5rem 0.65rem;
}
[data-testid="stMetricValue"] { font-weight: 800; }
[data-testid="stMetricValue"] > div { font-size: clamp(1.05rem, 1.35vw, 1.75rem); }
[data-testid="stHorizontalBlock"]:has([data-testid="stMetric"])
  > [data-testid="stColumn"]:first-child [data-testid="stMetricValue"] {
  color: var(--hdl-chili);
}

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

/* Bảng, khung mở rộng, thẻ món */
[data-testid="stDataFrame"] { border: 1px solid var(--hdl-line); border-radius: 14px; overflow: hidden; }
[data-testid="stExpander"] details { border-radius: 14px; }
[data-baseweb="tab-list"] { gap: 0.25rem; }
[data-baseweb="tab"] { font-weight: 600; }

/* Cửa sổ dưới 1100 px: các thẻ xếp chồng, mỗi thẻ hết bề ngang, để bảng và nút không bị bóp */
@media (max-width: 1100px) {
  [data-testid="stMainBlockContainer"] > [data-testid="stVerticalBlock"]
    > [data-testid="stHorizontalBlock"] > [data-testid="stColumn"],
  [data-testid="stMainBlockContainer"] > [data-testid="stVerticalBlock"]
    > * > [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {
    flex: 1 1 100%; width: 100%; align-self: stretch;
  }
}

/* Màn hình hẹp */
@media (max-width: 900px) {
  .hdl-brand { padding: 0.9rem 1rem; gap: 0.85rem; border-radius: 16px; }
  .hdl-logo { width: 54px; height: 54px; border-radius: 14px; }
  .hdl-logo svg { width: 42px; height: 42px; }
  .hdl-name { font-size: 1.8rem; }
  [data-testid="stMainBlockContainer"] > [data-testid="stVerticalBlock"]
    > [data-testid="stHorizontalBlock"] > [data-testid="stColumn"],
  [data-testid="stMainBlockContainer"] > [data-testid="stVerticalBlock"]
    > * > [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {
    padding: 0.8rem 0.7rem 0.95rem; border-radius: 14px;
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
