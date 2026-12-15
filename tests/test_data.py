"""Test hotpot/data.py (P1-A1): đọc menu, nồi, bàn mẫu, file instance."""

import math
from pathlib import Path

import pytest

from hotpot.data import Dish, load_broths, load_menu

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
