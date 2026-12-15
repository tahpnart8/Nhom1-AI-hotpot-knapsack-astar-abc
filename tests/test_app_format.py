"""Test định dạng số kiểu Việt Nam và dòng tiền nồi của app (module D)."""

from app_ui.format import (
    format_grams,
    format_money,
    format_num1,
    format_order_text,
    format_pct,
    format_qty,
    format_score,
)


def test_format_money():
    assert format_money(2988000) == "2.988.000 đ"
    assert format_money(298250.0) == "298.250 đ"
    assert format_money(0) == "0 đ"


def test_format_qty():
    assert format_qty(2.5) == "2,5 phần"
    assert format_qty(26.5) == "26,5 phần"
    assert format_qty(1) == "1 phần"
    assert format_qty(0.25) == "0,3 phần"  # nửa lên, không phải nửa về chẵn


def test_format_grams():
    assert format_grams(4650) == "4.650 g"
    assert format_grams(1800.0) == "1.800 g"


def test_format_score():
    assert format_score(1089) == "1.089"
    assert format_score(1092.3) == "1.092,3"
    assert format_score(1074.6) == "1.074,6"
    assert format_score(295.0) == "295"
    assert format_score(1088.8) == "1.088,8"


def test_format_num1_and_pct():
    assert format_num1(0.25) == "0,3"
    assert format_pct(0.957) == "95,7%"
    assert format_pct(0.996) == "99,6%"
    assert format_pct(1) == "100,0%"


def test_format_order_text():
    assert format_order_text(5, True) == "2 phần + 1 nửa phần"
    assert format_order_text(1, True) == "1 nửa phần"
    assert format_order_text(6, True) == "3 phần"
    assert format_order_text(3, False) == "3 phần"
