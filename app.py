"""App Streamlit "AnhHaiđilẫu" cho bài "Chốt món lẩu nhóm". Chỉ giao diện; thuật toán import từ hotpot/.

Đặc tả: docs/07-app-streamlit.md. Chạy: streamlit run app.py
"""

import streamlit as st

from app_ui import budget_pot, encoding, internals, menu_vote, mode, model_info, order, state, table, theme
from app_ui import whatif as whatif_block  # tránh nhầm với hotpot.whatif

st.set_page_config(page_title=theme.APP_NAME, page_icon=theme.LOGO_SVG, layout="wide")
theme.apply()  # CSS chung (P7-C2, issue #60)
theme.render_header()  # khối thương hiệu AnhHaiđilẫu, giữ dòng giới thiệu cũ

state.init_state()

# Khối 1, 2, 3 cạnh nhau như .setup của demo
c1, c2, c3 = st.columns(3)
with c1:
    table.render()
with c2:
    budget_pot.render()
with c3:
    mode.render()

# Khối 4 | khối 5 (docs/07 mục 3)
left, right = st.columns([3, 2])
with left:
    menu_vote.render()
with right:
    order.render()

# Khối 6 | khối 7
c6, c7 = st.columns(2)
with c6:
    encoding.render()
with c7:
    internals.render()

# Khối 8, 9 cả chiều ngang
whatif_block.render()
model_info.render()
