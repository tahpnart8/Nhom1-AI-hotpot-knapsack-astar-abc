"""Khối 9: Mô hình đang chạy (docs/07 mục 3, docs/12 chốt 73). Chủ khối: module A (P7-A2).

Gần như toàn chữ tĩnh, khớp docs/01 đến docs/04. Không gọi solve, astar, abc ở đây.
"""

from decimal import ROUND_HALF_UP, Decimal

import streamlit as st

from app_ui.format import format_num1
from hotpot.model import utility

# Các lượng q in trong dòng ví dụ u(q) (docs/01 mục 3)
EXAMPLE_QTYS = (0.5, 1, 1.5, 2, 2.5)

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

VARIABLE_TEXT = (
    "**Biến.** Mỗi món có đúng một số nguyên $s$ là số nửa phần quy đổi "
    "(món không bán nửa phần thì $s$ là số phần). "
    "Không bao giờ cần gọi hai nửa phần của cùng một món, vì hai nửa đắt hơn (hoặc bằng) một phần nguyên; "
    "nên mọi lượng 0,5; 1; 1,5... đều là một số phần nguyên cộng tối đa một nửa phần, "
    "và tiền luôn đúng giá thật ở mọi mức. **Điểm:** đĩa nguyên thứ $k$ được $r^{k-1}$ lần đĩa đầu, "
    "nửa phần được nửa giá trị của đĩa đang dở. "
    "Điểm giảm dần ngăn thuật toán dồn hết tiền vào một món rẻ (nếu $r = 1$, bàn 4 người chỉ còn 2 món). "
    "Món được thích nhiều chưa chắc được gọi, vì còn phải vừa tiền và vừa sức ăn."
)

ASTAR_TEXT = (
    r"**A\*.** Mỗi tầng của cây quyết định lượng của một món; nút con là các mức $s$ còn vừa tiền và sức ăn. "
    r"A\* luôn lấy nút có $f$ lớn nhất, với $f$ bằng điểm đã có cộng cận trên $UB$:"
)
ASTAR_F = r"f = \mathrm{value} + UB, \qquad UB = \min(UB_{w}, UB_{c})"
ASTAR_BOUNDS_TEXT = (
    r"$UB_w$ là cận theo sức ăn (mỗi nửa phần tốn đúng nửa số gam; tham lam theo điểm trên gam, "
    r"cho lấy phần lẻ). "
    r"$UB_c$ là cận theo tiền; mỗi bước được tính bằng giá rẻ nhất mà một bước có thể tốn "
    r"(nhỏ nhất của giá nửa phần và phần còn lại của giá). "
    r"Hai cận đều không thấp hơn điểm thật còn kiếm được, nên heuristic là admissible "
    r"và nút đích đầu tiên được lấy ra là tối ưu. "
    r"Cận được tính nhanh bằng mảng cộng dồn theo tầng nhưng cho đúng cùng giá trị. "
    r"Giới hạn trong app đếm theo **số nút sinh ra**: chế độ Chính xác (A\*) "
    r"tối đa 2.500.000 nút hoặc 3 giây."
)

ABC_TEXT = (
    "**ABC.** Mỗi nguồn thức ăn là một đơn gọi, tức vector nguyên $(s_1, \\dots, s_n)$. "
    "Ba pha ong thợ, ong quan sát, ong trinh sát theo Karaboga. "
    "Bước lân cận dùng đúng công thức (2.2), rồi làm tròn và kẹp vào khoảng cho phép:"
)
ABC_V = r"v_j = s_j + \varphi \, (s_j - s_{k,j}), \qquad \varphi \in [-1, 1]"
ABC_TAIL_TEXT = (
    "Nghiệm vượt giới hạn được sửa bằng cách bớt nửa phần kém đáng giá nhất, "
    "rồi thêm lại nửa phần đáng giá nhất còn vừa. Fitness là tổng điểm. "
    "Tham số mặc định: SN = 20, limit = 40, MCN = 150."
)

AUTO_TEXT = (
    r"**Tự động (thiết kế của nhóm).** ABC cho đơn gọi $L$ trước; rồi A\* chạy với $L$ làm đơn đã có, "
    r"cắt mọi nhánh có $f \le L$ và luôn giữ cận trên $U$ (tối đa 1.500.000 nút sinh ra hoặc 1,5 giây). "
    r"Có ba kết cục: A\* tìm được đơn tốt hơn (đơn đó đã được chứng minh tối ưu); "
    r"A\* duyệt hết mà không vượt $L$ (đơn của ABC được chứng minh tối ưu); "
    r"hoặc A\* chạm giới hạn (giữ đơn của ABC và báo đạt ít nhất bao nhiêu phần trăm mức tốt nhất). "
    r"Tỉ lệ đó tính bằng công thức sau, với $F$ là điểm của các món đã ghim:"
)
AUTO_RATIO = r"\frac{L + F}{U + F}"
AUTO_CLOSING = (
    r"ABC một mình không biết mình cách tối ưu bao xa; A\* một mình có thể chưa kịp ra đơn. "
    r"Ghép lại thì luôn có đơn ngay và luôn biết đơn tốt đến đâu."
)


def format_num2(x: float) -> str:
    """Làm tròn 2 chữ số thập phân rồi mới in, bỏ số 0 thừa, dấu phẩy Việt Nam: 1.3 -> "1,3", 1.78 -> "1,78".

    format.py chỉ có bản 1 chữ số; u(q) cần 2 chữ số.
    round(x, 9) trước để float như 1.3499999999999999 không lệch.
    """
    d = Decimal(str(round(x, 9))).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    text = f"{d:f}".rstrip("0").rstrip(".")
    return text.replace(".", ",")


def utility_example(r: float) -> str:
    """Dòng ví dụ u(q) theo r đang chọn; u lấy từ hotpot.model, không tự viết lại."""
    items = "; ".join(f"u({format_num2(q)}) = {format_num2(utility(q, r))}" for q in EXAMPLE_QTYS)
    return f"Với r = {format_num1(r)}: {items}."


def _render_formulas() -> None:
    """Phần Công thức: mỗi dòng một lời gọi st.latex, kèm chú thích ký hiệu."""
    st.markdown("**Công thức**")
    for formula in FORMULAS:
        st.latex(formula)
    st.markdown(SYMBOLS_NOTE)
    st.caption(utility_example(st.session_state["decay"]))


def _render_explanations() -> None:
    """Các phần Biến, A*, ABC, Tự động (docs/01 mục 2 và 6, docs/02, docs/03, docs/04 mục 1)."""
    st.markdown(VARIABLE_TEXT)
    st.markdown(ASTAR_TEXT)
    st.latex(ASTAR_F)
    st.markdown(ASTAR_BOUNDS_TEXT)
    st.markdown(ABC_TEXT)
    st.latex(ABC_V)
    st.markdown(ABC_TAIL_TEXT)
    st.markdown(AUTO_TEXT)
    st.latex(AUTO_RATIO)
    st.markdown(AUTO_CLOSING)


def render() -> None:
    """Khối 9: Mô hình đang chạy, nằm trong expander (chốt 73).

    Từ giao diện #60 khối này có tab "Mô hình" riêng nên expander mở sẵn (leader chốt trong review PR #63).
    """
    st.subheader("Mô hình đang chạy")
    with st.expander("Xem công thức và cách app tìm đơn gọi", expanded=True):
        _render_formulas()
        _render_explanations()
