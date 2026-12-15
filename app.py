"""App Streamlit "Chốt món lẩu nhóm". Chỉ giao diện; thuật toán import từ hotpot/.

Đặc tả: docs/07-app-streamlit.md. Chạy: streamlit run app.py
"""

import streamlit as st

st.set_page_config(page_title="Chốt món lẩu nhóm", layout="wide")
st.title("Chốt món lẩu nhóm")
st.caption("Gọi món nào, mỗi món mấy phần, để vừa tiền, vừa no, và cả bàn được ăn món mình thích nhất.")
