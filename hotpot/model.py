"""Mô hình toán, nguồn sự thật: docs/01-mo-hinh-toan.md. Port từ reference/demo_chot_mon_lau.html."""

from __future__ import annotations

from dataclasses import dataclass

from hotpot.data import Dish, Instance

APPETITE_G = {"it": 300, "vua": 450, "nhieu": 600}
DEFAULT_R = 0.6
EPS = 1e-9


@dataclass
class DishLevels:
    """Một món đã vào bài toán, với các mảng theo mức tương đối t."""

    dish: Dish
    V: int
    m: int
    T: int
    c: list[int]
    g: list[float]
    v: list[float]
    step_c: int
    step_g: float


@dataclass
class Problem:
    dishes: list[DishLevels]
    cap_money: int  # sau khi trừ nồi và ghim
    cap_gram: float
    cap_money0: int  # trước khi trừ ghim
    cap_gram0: float
    forced_value: float
    budget: int
    infeasible: bool
    r: float  # hệ số giảm, để to_order tính điểm tuyệt đối khi có ghim (docs/12 chốt 7)


def qty(d: Dish, s: int) -> float:
    raise NotImplementedError


def cost_of(d: Dish, s: int) -> int:
    raise NotImplementedError


def gram_of(d: Dish, s: int) -> float:
    raise NotImplementedError


def utility(q: float, r: float) -> float:
    raise NotImplementedError


def value_of(d: Dish, s: int, V: int, r: float) -> float:
    raise NotImplementedError


def build_problem(inst: Instance, budget: int | None = None) -> Problem:
    """Tiền xử lý docs/01 mục 5: trừ nồi, bỏ món V = 0 và món bị ban, trừ ghim, dựng c/g/v."""
    raise NotImplementedError


def check_feasible(inst: Instance, P: Problem, levels: list[int]) -> bool:
    """Kiểm tra độc lập từ dữ liệu món gốc (docs/04 mục 4), không dùng mảng c, g đã tính sẵn."""
    raise NotImplementedError


def to_order(P: Problem, levels: list[int]) -> list[dict]:
    """Đổi levels sang list {id, name, s, qty, cost, grams, value} (docs/05 mục 3)."""
    raise NotImplementedError
