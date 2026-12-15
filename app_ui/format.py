"""Định dạng số kiểu Việt Nam cho app: dấu chấm ngăn nghìn, dấu phẩy thập phân.

Thuần Python, không import streamlit. Làm tròn nửa lên như demo JS (docs/12 chốt 31, 41, 49).
"""

from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal


def _round(v: float, digits: int) -> Decimal:
    # Decimal(str(v)) tránh sai số nhị phân; round() của Python làm tròn về số chẵn nên không dùng.
    return Decimal(str(v)).quantize(Decimal(1).scaleb(-digits), rounding=ROUND_HALF_UP)


def _vn(d: Decimal) -> str:
    # "1,092.3" kiểu Mỹ -> "1.092,3" kiểu Việt Nam.
    return f"{d:,}".replace(",", "\0").replace(".", ",").replace("\0", ".")


def format_num1(x: float) -> str:
    """Tối đa 1 chữ số thập phân, bỏ ",0", không đơn vị: 1092.3 -> "1.092,3", 295.0 -> "295"."""
    d = _round(x, 1)
    if d == d.to_integral_value():
        d = d.quantize(Decimal(1))
    return _vn(d)


def format_money(v: float) -> str:
    """Làm tròn tới đồng: 2988000 -> "2.988.000 đ"."""
    return f"{_vn(_round(v, 0))} đ"


def format_qty(q: float) -> str:
    """Số phần, tối đa 1 chữ số thập phân: 2.5 -> "2,5 phần", 1 -> "1 phần"."""
    return f"{format_num1(q)} phần"


def format_grams(v: float) -> str:
    """Làm tròn tới gam: 4650 -> "4.650 g"."""
    return f"{_vn(_round(v, 0))} g"


def format_score(v: float) -> str:
    """Điểm, tối đa 1 chữ số thập phân (docs/12 chốt 31): 1074.6 -> "1.074,6"."""
    return format_num1(v)


def format_pct(x: float) -> str:
    """Tỉ lệ thành phần trăm, luôn 1 chữ số thập phân: 0.957 -> "95,7%", 1 -> "100,0%"."""
    return f"{_vn(_round(x * 100, 1))}%"


def format_order_text(s: int, half: bool) -> str:
    """Cách gọi thật của s nửa phần: (5, True) -> "2 phần + 1 nửa phần"; món không có nửa phần: s phần."""
    if not half:
        return f"{s} phần"
    whole, rest = divmod(s, 2)
    parts = []
    if whole:
        parts.append(f"{whole} phần")
    if rest:
        parts.append("1 nửa phần")
    return " + ".join(parts) if parts else "0 phần"
