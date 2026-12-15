"""Đọc menu, nồi, bàn mẫu thành Instance. Đặc tả: docs/05-kien-truc-code.md mục 3, docs/06-du-lieu.md."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Dish:
    id: str
    name: str
    cat: str
    price: int
    g: float
    half: bool
    hp: int  # 0 nếu món không có nửa phần


@dataclass
class Instance:
    """Một bàn ăn hoặc một bộ dữ liệu thực nghiệm."""

    dishes: list[Dish]
    appetites_g: list[float]
    budget: int
    pot_price: int
    votes: list[dict[str, int]]  # mỗi người: {dish_id: 0|1|2}
    r: float = 0.6
    pins: dict[str, int] = field(default_factory=dict)  # dish_id -> mức s tối thiểu
    bans: set[str] = field(default_factory=set)
    meta: dict = field(default_factory=dict)
    V_override: dict[str, int] | None = None  # chỉ dùng cho kiểu điểm strong (docs/06 mục 3.6)


def load_menu(path: str) -> list[Dish]:
    """Đọc data/menu_demo.csv (hoặc data/menu.csv) thành danh sách Dish."""
    raise NotImplementedError


def load_broths(path: str) -> dict[str, dict]:
    """Đọc file vị nồi thành {id: {"name": tên, "price": giá}} (docs/12 chốt 25)."""
    raise NotImplementedError


def load_preset(path: str, name: str, dishes: list[Dish]) -> Instance:
    """Đọc một bàn mẫu trong data/presets_demo.json.

    Vị nồi đọc từ broths_demo.csv cùng thư mục (docs/12 chốt 4, 26).
    """
    raise NotImplementedError


def load_instance_json(path: str) -> Instance:
    """Đọc một file instance theo schema docs/06-du-lieu.md mục 3.6."""
    raise NotImplementedError


def save_instance_json(inst: Instance, path: str) -> None:
    """Ghi Instance ra JSON theo schema docs/06-du-lieu.md mục 3.6."""
    raise NotImplementedError
