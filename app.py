"""App Streamlit "Chốt món lẩu nhóm". Chỉ giao diện; thuật toán import từ hotpot/.

Đặc tả: docs/07-app-streamlit.md. Chạy: streamlit run app.py
"""

import streamlit as st

from app_ui import budget_pot, encoding, internals, menu_vote, mode, model_info, order, state, table
from app_ui import whatif as whatif_block  # tránh nhầm với hotpot.whatif

st.set_page_config(page_title="Chốt món lẩu nhóm", layout="wide")
st.title("Chốt món lẩu nhóm")
st.caption("Gọi món nào, mỗi món mấy phần, để vừa tiền, vừa no, và cả bàn được ăn món mình thích nhất.")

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
