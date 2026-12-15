"""Đọc menu, nồi, bàn mẫu thành Instance. Đặc tả: docs/05-kien-truc-code.md mục 3, docs/06-du-lieu.md."""

from __future__ import annotations

import csv
import json
import os
from dataclasses import dataclass, field

BROTH_COLUMNS = ("id", "ten", "gia")
INSTANCE_REQUIRED_KEYS = ("budget", "pot_price", "dishes", "appetites_g", "votes")
MENU_COLUMNS = ("id", "ten", "nhom", "gia_phan", "gam_phan", "co_nua_phan", "gia_nua_phan")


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
    # utf-8-sig bỏ BOM của file lưu từ Excel; newline="" theo khuyến cáo của module csv
    with open(path, encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        missing = set(MENU_COLUMNS) - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"File menu thiếu cột: {', '.join(sorted(missing))}")
        dishes: list[Dish] = []
        seen: set[str] = set()
        for row in reader:
            dish = _parse_menu_row({k: (v or "").strip() for k, v in row.items() if k is not None})
            if dish.id in seen:
                raise ValueError(f"Trùng id món: {dish.id}")
            seen.add(dish.id)
            dishes.append(dish)
    return dishes


def _parse_menu_row(row: dict[str, str]) -> Dish:
    """Đổi một dòng CSV đã strip thành Dish; hp đọc đúng cột gia_nua_phan, không tự tính lại."""
    did = row["id"]
    if row["co_nua_phan"] not in ("0", "1"):  # bool("0") là True nên phải so chuỗi
        raise ValueError(f"Món {did}: co_nua_phan phải là 0 hoặc 1")
    half = row["co_nua_phan"] == "1"
    try:
        price, g = int(row["gia_phan"]), float(row["gam_phan"])
        hp = int(row["gia_nua_phan"]) if half else 0
    except ValueError:
        raise ValueError(f"Món {did}: giá và gam phải là số") from None
    if price <= 0 or g <= 0:  # để vòng tính trần S_d ở model.py luôn dừng
        raise ValueError(f"Món {did}: giá và gam phải dương")
    return Dish(id=did, name=row["ten"], cat=row["nhom"], price=price, g=g, half=half, hp=hp)


def load_broths(path: str) -> dict[str, dict]:
    """Đọc file vị nồi thành {id: {"name": tên, "price": giá}} (docs/12 chốt 25)."""
    with open(path, encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        missing = set(BROTH_COLUMNS) - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"File nồi thiếu cột: {', '.join(sorted(missing))}")
        broths: dict[str, dict] = {}
        for row in reader:
            cells = {k: (v or "").strip() for k, v in row.items() if k is not None}
            try:
                price = int(cells["gia"])  # tiền luôn là int (AGENTS.md mục 3 luật 7)
            except ValueError:
                raise ValueError(f"Vị nồi {cells['id']}: giá phải là số nguyên") from None
            broths[cells["id"]] = {"name": cells["ten"], "price": price}
    return broths


def load_preset(path: str, name: str, dishes: list[Dish]) -> Instance:
    """Đọc một bàn mẫu trong data/presets_demo.json.

    Vị nồi đọc từ broths_demo.csv cùng thư mục (docs/12 chốt 4, 26).
    """
    with open(path, encoding="utf-8") as f:
        root = json.load(f)
    if name not in root["presets"]:
        raise KeyError(f"Không có bàn mẫu '{name}' trong {path}")
    p = root["presets"][name]
    members = p["members"]
    # Bảng sức ăn lấy từ chính file JSON, không import hotpot.model (model import data nên sẽ thành vòng)
    appetites_g = [_appetite_grams(root["appetite_g"], m["appetite"]) for m in members]
    dish_ids = {d.id for d in dishes}
    votes = [_member_votes(p["votes"].get(m["name"], {}), m["name"], dish_ids) for m in members]
    broths = load_broths(os.path.join(os.path.dirname(path), "broths_demo.csv"))
    pot_price = _pot_price(p["broths"], p["pot_size"], broths)
    meta = {
        "id": name,
        "people": len(members),
        "names": [m["name"] for m in members],
        "pot_size": p["pot_size"],
        "broths": list(p["broths"]),
    }
    return Instance(
        dishes=list(dishes),
        appetites_g=appetites_g,
        budget=int(p["budget"]),
        pot_price=pot_price,
        votes=votes,
        r=float(root["decay_r"]),
        pins={},
        bans=set(),
        meta=meta,
        V_override=None,
    )


def _appetite_grams(table: dict[str, float], level: str) -> float:
    if level not in table:
        raise ValueError(f"Sức ăn không hợp lệ: {level} (chỉ nhận it, vua, nhieu)")
    return float(table[level])


def _member_votes(raw: dict[str, int], who: str, dish_ids: set[str]) -> dict[str, int]:
    """Phiếu của một người: mỗi phiếu là 0, 1 hoặc 2 và món phải có trong menu."""
    votes: dict[str, int] = {}
    for dish_id, v in raw.items():
        if dish_id not in dish_ids:
            raise ValueError(f"Bình chọn có món không có trong menu: {dish_id} (người: {who})")
        if v not in (0, 1, 2):
            raise ValueError(f"Bình chọn không hợp lệ: {v} (người: {who}, món: {dish_id})")
        votes[dish_id] = int(v)
    return votes


def _pot_price(broth_ids: list[str], pot_size: int, prices: dict[str, dict]) -> int:
    """Tiền nồi = tổng giá các vị broths[:pot_size], như JS (docs/12 chốt 9)."""
    if len(broth_ids) < pot_size:
        raise ValueError("Số vị ít hơn số ngăn nồi")
    for b in broth_ids[:pot_size]:
        if b not in prices:
            raise ValueError(f"Không có giá cho vị nồi: {b}")
    return sum(prices[b]["price"] for b in broth_ids[:pot_size])


def load_instance_json(path: str) -> Instance:
    """Đọc một file instance theo schema docs/06-du-lieu.md mục 3.6."""
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    missing = [k for k in INSTANCE_REQUIRED_KEYS if k not in data]
    if missing:
        raise ValueError(f"File instance thiếu khoá: {', '.join(missing)}")
    override = data.get("V_override")
    return Instance(
        dishes=[_dish_from_json(x) for x in data["dishes"]],
        appetites_g=[float(a) for a in data["appetites_g"]],
        budget=int(data["budget"]),
        pot_price=int(data["pot_price"]),
        votes=[{k: int(v) for k, v in person.items()} for person in data["votes"]],
        r=float(data.get("r", 0.6)),
        pins={},  # schema không có pins và bans (docs/12 chốt 6)
        bans=set(),
        meta=dict(data.get("meta", {})),
        V_override=None if override is None else {k: int(v) for k, v in override.items()},
    )


def _dish_from_json(x: dict) -> Dish:
    return Dish(
        id=str(x["id"]),
        name=x["name"],
        cat=x["cat"],
        price=int(x["price"]),
        g=float(x["g"]),
        half=bool(x["half"]),
        hp=int(x["hp"]),
    )


def save_instance_json(inst: Instance, path: str) -> None:
    """Ghi Instance ra JSON theo schema docs/06-du-lieu.md mục 3.6."""
    # Thứ tự khoá đúng schema; pins và bans không ghi (docs/12 chốt 6)
    obj = {
        "meta": inst.meta,
        "r": inst.r,
        "budget": inst.budget,
        "pot_price": inst.pot_price,
        "dishes": [
            {"id": d.id, "name": d.name, "cat": d.cat, "price": d.price, "g": d.g, "half": d.half, "hp": d.hp}
            for d in inst.dishes
        ],
        "appetites_g": inst.appetites_g,
        "votes": inst.votes,
        "V_override": inst.V_override,
    }
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)
