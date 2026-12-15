"""Sinh một bộ dữ liệu từ config và seed. Đặc tả: docs/06-du-lieu.md mục 3, docs/12 chốt 2, 18–23."""

from __future__ import annotations

import math

import numpy as np

from hotpot.data import Dish, Instance

GENERATOR_VERSION = "1.0"
CATS = ["Bò", "Heo", "Hải sản", "Viên & đậu hũ", "Rau & nấm", "Tinh bột", "Món lạ"]
PRICE_RANGE = {
    "Bò": (120_000, 220_000),
    "Heo": (80_000, 130_000),
    "Hải sản": (90_000, 190_000),
    "Viên & đậu hũ": (50_000, 80_000),
    "Rau & nấm": (35_000, 70_000),
    "Tinh bột": (25_000, 45_000),
    "Món lạ": (60_000, 120_000),
}
HALF_RATIO = 0.8


def round_half_up(x: float) -> int:
    """Làm tròn nửa lên như Math.round của JS; round() của Python làm tròn về số chẵn."""
    return math.floor(x + 0.5)


def half_price(price: int) -> int:
    """Giá nửa phần = round(0,55 · giá / 1000) · 1000, tính bằng số nguyên (docs/01 mục 1)."""
    return (price * 55 + 50_000) // 100_000 * 1000


def make_dishes(rng: np.random.Generator, n: int) -> list[Dish]:
    """Sinh n món tổng hợp; thứ tự rút mỗi món: giá, có nửa phần, gam (như pilot JS)."""
    dishes = []
    for i in range(n):
        cat = CATS[i % 7]
        lo, hi = PRICE_RANGE[cat]
        price = round_half_up((lo + rng.random() * (hi - lo)) / 1000) * 1000
        half = bool(rng.random() < HALF_RATIO)
        g = round_half_up((100 + rng.random() * 200) / 10) * 10
        hp = half_price(price) if half else 0
        dish = Dish(id=f"d{i + 1:02d}", name=f"Món {i + 1}", cat=cat,
                    price=int(price), g=int(g), half=half, hp=int(hp))
        dishes.append(dish)
    return dishes


def generate(config: dict, seed: int) -> Instance:
    raise NotImplementedError
