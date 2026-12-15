"""App Streamlit "AnhHaiđilẫu" cho bài "Chốt món lẩu nhóm". Chỉ giao diện; thuật toán import từ hotpot/.

Đặc tả: docs/07-app-streamlit.md. Chạy: streamlit run app.py

Bố cục do leader chốt trong review PR #63: thiết lập (khối 1, 2, 3) ở sidebar, trang chính là khối thương
hiệu rồi bốn tab. Khối 5 phải chạy trước khối 8 và khối 6 vì hai khối đó đọc last_result do khối 5 ghi;
st.tabs vẫn chạy nội dung của mọi tab ở mỗi lần chạy, nên giữ thứ tự gọi như dưới.
"""

import streamlit as st

from app_ui import budget_pot, encoding, internals, menu_vote, mode, model_info, order, state, table, theme
from app_ui import whatif as whatif_block  # tránh nhầm với hotpot.whatif

st.set_page_config(
    page_title=theme.APP_NAME, page_icon=theme.LOGO_SVG, layout="wide", initial_sidebar_state="auto"
)
theme.apply()  # CSS chung (P7-C2, issue #60)

state.init_state()

# Sidebar: khối 1, 2, 3 theo thứ tự thao tác; số thứ tự vẽ bằng CSS (theme.py)
with st.sidebar:
    theme.render_sidebar_title()
    for step, block in enumerate((table, budget_pot, mode), start=1):
        with st.container(key=f"{theme.STEP_KEY}{step}"):
            block.render()

theme.render_header()  # khối thương hiệu AnhHaiđilẫu, giữ dòng giới thiệu cũ

tab_order, tab_whatif, tab_inside, tab_model = st.tabs(theme.MAIN_TABS, key=theme.TABS_KEY)
with tab_order:
    theme.render_flow()  # dải ba bước cho người mới (leader góp ý UX trong PR #63)
    # Thanh tóm tắt dính đầu tab; điền sau khối 5 để số là của lần chạy này. Trong lúc đang giải, Streamlit
    # vẫn hiện thanh của lần trước cho tới khi có thanh mới
    summary = st.container(key=theme.SUMMARY_KEY)
    # Khối 4 | khối 5 (cột phải rộng hơn vì có bảng đơn gọi)
    left, right = st.columns([5, 6], gap="medium")
    with left, st.container(key=f"{theme.CARD_KEY}menu"):
        menu_vote.render()
    with right, st.container(key=f"{theme.CARD_KEY}order"):
        order.render()
    with summary:
        order.render_summary()
with tab_whatif, st.container(key=f"{theme.CARD_KEY}whatif"):
    whatif_block.render()
with tab_inside:
    with st.container(key=f"{theme.CARD_KEY}internals"):
        internals.render()
    with st.container(key=f"{theme.CARD_KEY}encoding"):
        encoding.render()
with tab_model, st.container(key=f"{theme.CARD_KEY}model"):
    model_info.render()
