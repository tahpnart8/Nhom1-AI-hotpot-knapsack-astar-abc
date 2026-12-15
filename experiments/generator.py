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


APPETITES = [300, 450, 600]
LIKES_MIN, LIKES_MAX = 6, 10
LOVE_PROB = 0.3


def pick_likes(rng: np.random.Generator, dishes: list[Dish], score: str, likes: int) -> list[int]:
    """Chọn `likes` món khác nhau mà một người thích, theo kiểu điểm (docs/06 mục 3.3, docs/12 chốt 19)."""
    n = len(dishes)
    if score == "rand":
        return [int(j) for j in rng.choice(n, size=likes, replace=False)]
    if score == "weak":
        max_price = max(d.price for d in dishes)
        w = np.array([0.5 + d.price / max_price for d in dishes])
        return [int(j) for j in rng.choice(n, size=likes, replace=False, p=w / w.sum())]
    # strong: mỗi lượt rút 3 món người này chưa thích, lấy món đắt nhất; hoà giữ món rút trước như pilot
    remaining = list(range(n))
    chosen = []
    for _ in range(likes):
        best = -1
        for _ in range(3):
            j = remaining[int(rng.integers(0, len(remaining)))]
            if best < 0 or dishes[j].price > dishes[best].price:
                best = j
        chosen.append(best)
        remaining.remove(best)
    return chosen


def make_people(rng: np.random.Generator, dishes: list[Dish], people: int, score: str):
    """Sinh sức ăn và bình chọn từng người; thứ tự rút: sức ăn, số món thích, các món, phiếu từng món."""
    appetites, votes = [], []
    for _ in range(people):
        appetites.append(APPETITES[int(rng.integers(0, 3))])
        likes = int(rng.integers(LIKES_MIN, LIKES_MAX + 1))
        picked = pick_likes(rng, dishes, score, likes)
        votes.append({dishes[j].id: (2 if rng.random() < LOVE_PROB else 1) for j in picked})
    return appetites, votes


def strong_v_override(dishes: list[Dish], votes: list[dict[str, int]]) -> dict[str, int]:
    """V_d cuối (đã gồm ×10) của kiểu strong: 10 · max(1, round_half_up(giá / 40.000)) (docs/12 chốt 2)."""
    liked = {dish_id for person in votes for dish_id in person}
    return {d.id: 10 * max(1, (d.price + 20_000) // 40_000) for d in dishes if d.id in liked}


def generate(config: dict, seed: int) -> Instance:
    raise NotImplementedError
