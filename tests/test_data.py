"""Test hotpot/data.py (P1-A1): đọc menu, nồi, bàn mẫu, file instance."""

import dataclasses
import json
import math
from pathlib import Path

import pytest

from hotpot.data import (
    Dish,
    load_broths,
    load_instance_json,
    load_menu,
    load_preset,
    save_instance_json,
)

DATA = Path(__file__).parent.parent / "data"
MENU_HEADER = "id,ten,nhom,gia_phan,gam_phan,co_nua_phan,gia_nua_phan"


@pytest.fixture(scope="module")
def menu() -> list[Dish]:
    return load_menu(str(DATA / "menu_demo.csv"))


def test_load_menu_demo(menu):
    assert len(menu) == 34
    assert menu[0] == Dish("bo1", "Ba chỉ bò Mỹ", "Bò", 169000, 200.0, True, 93000)
    assert menu[-1].id == "ml4"
    assert len({d.id for d in menu}) == 34
    assert all(type(d.price) is int and type(d.hp) is int for d in menu)


def test_load_menu_no_half(menu):
    assert {d.id for d in menu if not d.half} == {"rn6", "tb1", "tb2"}
    by_id = {d.id: d for d in menu}
    assert all(by_id[i].hp == 0 for i in ("rn6", "tb1", "tb2"))
    assert by_id["tb2"].price == 25000
    assert by_id["tb2"].g == 100.0


def test_load_menu_hp_rule(menu):
    # docs/06 mục 1: giá nửa phần = làm tròn nửa lên của 0,55 × giá / 1000, nhân 1000
    for d in menu:
        if d.half:
            assert d.hp == math.floor(0.55 * d.price / 1000 + 0.5) * 1000, d.id
    assert menu[0].hp == 93000


def _write(path: Path, text: str, encoding: str = "utf-8") -> str:
    path.write_text(text, encoding=encoding, newline="")
    return str(path)


def test_load_menu_errors(tmp_path):
    row = "bo1,Ba chỉ bò Mỹ,Bò,169000,200,1,93000"
    no_gram = "id,ten,nhom,gia_phan,co_nua_phan,gia_nua_phan\nbo1,Bò,Bò,169000,1,93000\n"
    with pytest.raises(ValueError, match="gam_phan"):
        load_menu(_write(tmp_path / "a.csv", no_gram))
    with pytest.raises(ValueError, match="Trùng id món: bo1"):
        load_menu(_write(tmp_path / "b.csv", f"{MENU_HEADER}\n{row}\n{row}\n"))
    bad_half = f"{MENU_HEADER}\nbo1,Bò,Bò,169000,200,2,93000\n"
    with pytest.raises(ValueError, match="co_nua_phan phải là 0 hoặc 1"):
        load_menu(_write(tmp_path / "c.csv", bad_half))
    with pytest.raises(ValueError, match="giá và gam phải dương"):
        load_menu(_write(tmp_path / "d.csv", f"{MENU_HEADER}\nbo1,Bò,Bò,0,200,1,93000\n"))
    with pytest.raises(ValueError, match="giá và gam phải dương"):
        load_menu(_write(tmp_path / "e.csv", f"{MENU_HEADER}\nbo1,Bò,Bò,169000,-5,1,93000\n"))


def test_load_menu_utf8_bom_and_extra_column(tmp_path):
    text = f"{MENU_HEADER},nguon\n bo1 , Ba chỉ bò Mỹ ,Bò,169000,200,1,93000,quán A\n"
    dishes = load_menu(_write(tmp_path / "bom.csv", text, encoding="utf-8-sig"))
    assert dishes == [Dish("bo1", "Ba chỉ bò Mỹ", "Bò", 169000, 200.0, True, 93000)]


def test_load_broths():
    broths = load_broths(str(DATA / "broths_demo.csv"))
    assert list(broths) == ["mala", "cachua", "nam", "xuong"]  # đúng thứ tự dòng trong file
    assert broths["mala"] == {"name": "Mala cay", "price": 99000}
    assert {k: v["price"] for k, v in broths.items()} == {
        "mala": 99000,
        "cachua": 89000,
        "nam": 89000,
        "xuong": 79000,
    }
    assert all(type(v["price"]) is int for v in broths.values())


def test_load_broths_errors_and_extra_column(tmp_path):
    with pytest.raises(ValueError, match="File nồi thiếu cột: gia"):
        load_broths(_write(tmp_path / "a.csv", "id,ten\nmala,Mala cay\n"))
    text = "id,ten,gia,nguon\nmala, Mala cay ,99000,quán A\n"
    ok = load_broths(_write(tmp_path / "b.csv", text, encoding="utf-8-sig"))
    assert ok == {"mala": {"name": "Mala cay", "price": 99000}}


PRESETS = str(DATA / "presets_demo.json")


def _count_per_person(inst) -> list[int]:
    return [len(v) for v in inst.votes]


def _total_votes(inst, dish_id: str | None = None) -> int:
    return sum(v for person in inst.votes for k, v in person.items() if dish_id in (None, k))


def test_load_preset_ban_4(menu):
    inst = load_preset(PRESETS, "ban_4_nguoi", menu)
    assert inst.budget == 1200000
    assert inst.pot_price == 188000
    assert inst.appetites_g == [450.0, 600.0, 300.0, 450.0]
    assert sum(inst.appetites_g) == 1800
    assert len(inst.votes) == 4
    assert _count_per_person(inst) == [8, 11, 9, 11]
    assert inst.votes[0]["bo1"] == 2
    assert _total_votes(inst) == 54
    assert _total_votes(inst, "bo1") == 5
    assert inst.r == 0.6
    assert inst.pins == {}
    assert inst.bans == set()
    assert inst.V_override is None
    assert len(inst.dishes) == 34
    assert type(inst.budget) is int and type(inst.pot_price) is int
    assert inst.meta == {
        "id": "ban_4_nguoi",
        "people": 4,
        "names": ["An", "Bình", "Chi", "Dũng"],
        "pot_size": 2,
        "broths": ["mala", "cachua"],
    }


def test_load_preset_ban_10(menu):
    inst = load_preset(PRESETS, "ban_10_nguoi", menu)
    assert inst.budget == 3000000
    assert inst.pot_price == 356000
    assert sum(inst.appetites_g) == 4650
    assert len(inst.appetites_g) == 10
    assert _count_per_person(inst) == [7, 8, 8, 9, 7, 7, 8, 7, 7, 8]
    assert _total_votes(inst) == 112
    assert _total_votes(inst, "bo1") == 10  # V = 10 × 10 ở docs/01 mục 3
    assert inst.meta["people"] == 10
    assert inst.meta["pot_size"] == 4
    assert inst.meta["broths"] == ["mala", "cachua", "nam", "xuong"]


def _load_edited(tmp_path, menu, edit):
    """Sao chép bàn mẫu và broths vào thư mục tạm, cho `edit` sửa bàn 4 người rồi đọc lại."""
    root = json.loads(Path(PRESETS).read_text(encoding="utf-8"))
    edit(root["presets"]["ban_4_nguoi"])
    (tmp_path / "broths_demo.csv").write_bytes((DATA / "broths_demo.csv").read_bytes())
    path = _write(tmp_path / "presets_demo.json", json.dumps(root, ensure_ascii=False))
    return load_preset(path, "ban_4_nguoi", menu)


def test_load_preset_member_without_votes(tmp_path, menu):
    inst = _load_edited(tmp_path, menu, lambda p: p["votes"].pop("An"))
    assert inst.votes[0] == {}  # người không có phiếu thì được {}, không làm lệch thứ tự members
    assert _count_per_person(inst) == [0, 11, 9, 11]


def test_load_preset_errors(tmp_path, menu):
    with pytest.raises(KeyError):
        load_preset(PRESETS, "ban_3_nguoi", menu)
    with pytest.raises(ValueError, match="không có trong menu: xx1"):
        _load_edited(tmp_path, menu, lambda p: p["votes"]["An"].update(xx1=1))
    with pytest.raises(ValueError, match="Sức ăn không hợp lệ: rat_nhieu"):
        _load_edited(tmp_path, menu, lambda p: p["members"][0].update(appetite="rat_nhieu"))
    with pytest.raises(ValueError, match="Bình chọn không hợp lệ: 3"):
        _load_edited(tmp_path, menu, lambda p: p["votes"]["An"].update(bo1=3))
    with pytest.raises(ValueError, match="Không có giá cho vị nồi: la_hat"):
        _load_edited(tmp_path, menu, lambda p: p["broths"].__setitem__(0, "la_hat"))
    with pytest.raises(ValueError, match="Số vị ít hơn số ngăn nồi"):
        _load_edited(tmp_path, menu, lambda p: p.update(pot_size=3))


def test_instance_json_roundtrip(tmp_path, menu):
    inst = load_preset(PRESETS, "ban_10_nguoi", menu)
    path = str(tmp_path / "ban10.json")
    save_instance_json(inst, path)
    assert load_instance_json(path) == inst


def test_instance_json_ignores_pins_and_bans(tmp_path, menu):
    inst = load_preset(PRESETS, "ban_4_nguoi", menu)
    path = str(tmp_path / "ban4.json")
    save_instance_json(dataclasses.replace(inst, pins={"bo1": 3}, bans={"bo2"}), path)
    back = load_instance_json(path)
    assert back.pins == {} and back.bans == set()
    assert back == inst


def test_instance_json_v_override(tmp_path, menu):
    inst = load_preset(PRESETS, "ban_10_nguoi", menu)
    path = str(tmp_path / "ov.json")
    save_instance_json(dataclasses.replace(inst, V_override={"bo1": 4}), path)
    assert load_instance_json(path).V_override == {"bo1": 4}
    save_instance_json(inst, path)
    assert json.loads(Path(path).read_text(encoding="utf-8"))["V_override"] is None
    assert load_instance_json(path).V_override is None


def test_instance_json_schema_utf8(tmp_path, menu):
    inst = load_preset(PRESETS, "ban_10_nguoi", menu)
    path = tmp_path / "sub" / "dir" / "ban10.json"  # thư mục cha chưa có, hàm phải tự tạo
    save_instance_json(inst, str(path))
    text = path.read_text(encoding="utf-8")
    assert "Ba chỉ bò Mỹ" in text and "\\u" not in text
    obj = json.loads(text)
    assert list(obj) == ["meta", "r", "budget", "pot_price", "dishes", "appetites_g", "votes", "V_override"]
    assert set(obj) == {"meta", "r", "budget", "pot_price", "dishes", "appetites_g", "votes", "V_override"}
    assert list(obj["dishes"][0]) == ["id", "name", "cat", "price", "g", "half", "hp"]
    del obj["budget"]
    path.write_text(json.dumps(obj, ensure_ascii=False), encoding="utf-8")
    with pytest.raises(ValueError, match="File instance thiếu khoá: budget"):
        load_instance_json(str(path))


def test_instance_json_defaults(tmp_path):
    dish = {"id": "d01", "name": "Món 1", "cat": "Bò", "price": 20000, "g": 100, "half": False, "hp": 0}
    text = json.dumps(
        {
            "budget": 100000,
            "pot_price": 50000,
            "dishes": [dish],
            "appetites_g": [450],
            "votes": [{"d01": 2}],
        }
    )
    inst = load_instance_json(_write(tmp_path / "min.json", text))
    assert inst.r == 0.6 and inst.meta == {} and inst.V_override is None
    assert inst.dishes == [Dish("d01", "Món 1", "Bò", 20000, 100.0, False, 0)]
