"""Khối 9: Mô hình đang chạy (docs/07 mục 3, docs/12 chốt 73). Chủ khối: module A (P7-A2).

Gần như toàn chữ tĩnh, khớp docs/01 đến docs/04. Không gọi solve, astar, abc ở đây.
"""

import streamlit as st

# Công thức (docs/01 mục 3, 4). Chỉ ASCII vì KaTeX có thể hiển thị sai ký tự tiếng Việt;
# giải thích bằng tiếng Việt để ở st.markdown. Dấu phẩy thập phân trong LaTeX viết 0{,}55.
FORMULAS = (
    r"\max \; \sum_{d} V_d \, u(q_d), \qquad "
    r"q_d = \begin{cases} s_d / 2 & h_d > 0 \\ s_d & h_d = 0 \end{cases}",
    r"\sum_{d} c_d(s_d) \le B - P_0, \qquad \sum_{d} w_d(s_d) \le G, \qquad s_d \in \{0, 1, \dots, S_d\}",
    r"c_d(s) = \begin{cases} \lfloor s/2 \rfloor \, p_d + (s \bmod 2) \, h_d & h_d > 0 \\ "
    r"s \, p_d & h_d = 0 \end{cases}, \qquad h_d = 1000 \cdot \operatorname{round}(0{,}55 \, p_d / 1000)",
    r"w_d(s) = q_d \, g_d, \qquad V_d = 10 \sum_{p} \mathrm{vote}_{p,d}",
    r"u(q) = \sum_{k=0}^{\lfloor q \rfloor - 1} r^{k} + (q - \lfloor q \rfloor) \, r^{\lfloor q \rfloor}",
)

SYMBOLS_NOTE = (
    "Trong đó $B$ là ngân sách cả bàn; $P_0$ là tiền nồi (tổng giá vị các ngăn); "
    "$G$ là sức ăn cả bàn (mỗi người ít 300, vừa 450, nhiều 600 g); "
    "$p_d$ là giá một phần; $h_d$ là giá nửa phần ($h_d = 0$ nếu món không bán nửa phần); "
    "$g_d$ là gam một phần; $\\mathrm{vote} \\in \\{0, 1, 2\\}$ là phiếu bình chọn; "
    '$r$ là hệ số giảm cho mỗi đĩa thêm, chỉnh ở ô "Gọi thêm đĩa cùng món"; '
    "$S_d$ là trần số bước của món, tự suy ra từ sức ăn và ngân sách chứ không đặt tay."
)


def _render_formulas() -> None:
    """Phần Công thức: mỗi dòng một lời gọi st.latex, kèm chú thích ký hiệu."""
    st.markdown("**Công thức**")
    for formula in FORMULAS:
        st.latex(formula)
    st.markdown(SYMBOLS_NOTE)


def render() -> None:
    """Khối 9: Mô hình đang chạy, nằm trong expander đóng sẵn (chốt 73)."""
    st.subheader("Mô hình đang chạy")
    with st.expander("Xem công thức và cách app tìm đơn gọi", expanded=False):
        _render_formulas()
