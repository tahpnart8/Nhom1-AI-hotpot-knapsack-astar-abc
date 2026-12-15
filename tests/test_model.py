"""Test hotpot/model.py (P1-A2): tiền, gam, điểm, dựng bài toán, kiểm tra nghiệm."""

import pytest

from hotpot.data import Dish
from hotpot.model import cost_of, gram_of, qty

# Dish dựng tay, đúng dòng đầu của menu_demo.csv và món không có nửa phần
BO1 = Dish("bo1", "Ba chỉ bò Mỹ", "Bò", 169000, 200.0, True, 93000)
RN6 = Dish("rn6", "Bắp Mỹ", "Rau & nấm", 39000, 250.0, False, 0)


def test_bo1_table_money_gram():
    # docs/01 mục 3, s = 0..6
    assert [qty(BO1, s) for s in range(7)] == [0, 0.5, 1, 1.5, 2, 2.5, 3]
    assert [cost_of(BO1, s) for s in range(7)] == [0, 93000, 169000, 262000, 338000, 431000, 507000]
    assert [gram_of(BO1, s) for s in range(7)] == [0, 100, 200, 300, 400, 500, 600]


def test_no_half_dish():
    assert [qty(RN6, s) for s in (1, 2, 3)] == [1, 2, 3]
    assert [cost_of(RN6, s) for s in (1, 2, 3)] == [39000, 78000, 117000]
    assert [gram_of(RN6, s) for s in (1, 2, 3)] == [250, 500, 750]
    assert type(cost_of(RN6, 2)) is int
    assert type(cost_of(BO1, 3)) is int
    assert qty(BO1, 1) == pytest.approx(0.5, abs=1e-9)  # không bị chia nguyên thành 0
