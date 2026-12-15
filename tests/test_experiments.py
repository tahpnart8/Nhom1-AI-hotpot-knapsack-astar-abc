"""Test bộ sinh dữ liệu thực nghiệm (docs/06 mục 3, docs/12 chốt 2, 18–23)."""

import csv
import dataclasses
import re
from collections import Counter

import pytest

from experiments import compute_opt
from experiments.generator import (
    CATS,
    NO_MONEY_LIMIT,
    PRICE_RANGE,
    generate,
    half_price,
    instance_id,
    round_half_up,
)
from experiments.make_datasets import dataset_configs, main
from hotpot.astar import astar
from hotpot.data import load_menu, load_preset, save_instance_json
from hotpot.greedy import greedy
from hotpot.model import build_problem
from hotpot.reference import solve_reference

STRONG = {"dataset": "D3", "n": 40, "people": 10, "score": "strong", "tight": "money"}


def _cfg(dataset="D2", n=40, people=10, score="rand", tight="base"):
    return {"dataset": dataset, "n": n, "people": people, "score": score, "tight": tight}


def test_round_half_up_matches_js():
    # round() của Python cho 16.000 và 2; Math.round của JS cho 17.000 và 3
    assert half_price(30_000) == 17_000
    assert half_price(70_000) == 39_000
    assert half_price(169_000) == 93_000
    assert round_half_up(2.5) == 3


def test_generate_reproducible():
    assert generate(STRONG, 3) == generate(STRONG, 3)
    assert generate(STRONG, 4) != generate(STRONG, 3)


def test_datasets_do_not_collide():
    # cùng n, người, kiểu điểm, seed nhưng khác bộ dữ liệu thì khác dữ liệu (chốt 20)
    assert generate(_cfg("D1", 20, 4), 1).votes != generate(_cfg("D2", 20, 4), 1).votes


def test_meta_and_name():
    meta = generate(STRONG, 3).meta
    assert meta["id"] == "D3_n40_p10_strong_money_s3"
    assert meta["generator_version"].startswith("1.0+numpy")
    assert {"id", "dataset", "n", "people", "score", "tight", "seed", "generator_version"} <= set(meta)


def test_dish_ranges_and_int_money():
    for seed in range(1, 11):
        inst = generate(_cfg(n=120, people=20), seed)
        for i, d in enumerate(inst.dishes):
            lo, hi = PRICE_RANGE[CATS[i % 7]]
            assert d.cat == CATS[i % 7]
            assert lo <= d.price <= hi and d.price % 1000 == 0
            assert 100 <= d.g <= 300 and d.g % 10 == 0
            assert d.hp == (half_price(d.price) if d.half else 0)
            assert type(d.price) is int and type(d.hp) is int
        assert type(inst.budget) is int and type(inst.pot_price) is int


def test_half_ratio():
    dishes = [d for seed in range(1, 11) for d in generate(_cfg(n=120, people=20), seed).dishes]
    assert len(dishes) == 1200
    assert 0.75 <= sum(d.half for d in dishes) / len(dishes) <= 0.85


@pytest.mark.parametrize("score", ["rand", "weak", "strong"])
def test_votes(score):
    votes = [v for seed in range(1, 11) for v in generate(_cfg("D3", score=score, tight="money"), seed).votes]
    values = [x for person in votes for x in person.values()]
    assert all(6 <= len(person) <= 10 for person in votes)  # dict nên các món tự khác nhau
    assert set(values) <= {1, 2}
    assert 0.2 <= values.count(2) / len(values) <= 0.4


def test_appetites():
    inst = generate(_cfg(n=60, people=20), 1)
    assert set(inst.appetites_g) <= {300, 450, 600} and len(inst.appetites_g) == 20


def test_pot_and_budget():
    assert generate(_cfg(people=6), 1).pot_price == 188_000
    assert generate(_cfg(people=7), 1).pot_price == 356_000
    assert generate(_cfg(people=10), 1).budget == 3_000_000
    assert generate(_cfg("D3", tight="money"), 1).budget == 2_000_000
    assert generate(_cfg("D3", tight="gram"), 1).budget == 4_500_000


def test_strong_v_override():
    inst = generate(STRONG, 3)
    liked = {dish_id for person in inst.votes for dish_id in person}
    assert set(inst.V_override) == liked
    prices = {d.id: d.price for d in inst.dishes}
    for dish_id, v in inst.V_override.items():
        assert v == 10 * max(1, (prices[dish_id] + 20_000) // 40_000) and 10 <= v <= 60
    assert generate(_cfg("D3", score="rand", tight="money"), 3).V_override is None
    assert generate(_cfg("D3", score="weak", tight="money"), 3).V_override is None


def test_strong_prefers_expensive_dishes():
    def mean_liked_price(score):
        insts = [generate(_cfg("D3", score=score, tight="money"), s) for s in range(1, 11)]
        prices = [d.price for inst in insts for d in inst.dishes
                  if any(d.id in person for person in inst.votes)]
        return sum(prices) / len(prices)
    assert mean_liked_price("strong") > mean_liked_price("rand")


BOTH = dataset_configs(both=True)


def _used(P, levels):
    money = sum(x.c[t] for x, t in zip(P.dishes, levels, strict=True))
    gram = sum(x.g[t] for x, t in zip(P.dishes, levels, strict=True))
    return money, gram


def test_both_reproducible(tmp_path):
    cfg = _cfg("D3", score="strong", tight="both")
    a, b = tmp_path / "a.json", tmp_path / "b.json"
    save_instance_json(generate(cfg, 2), str(a))
    save_instance_json(generate(cfg, 2), str(b))
    assert a.read_bytes() == b.read_bytes()
    assert generate(cfg, 2).meta["tight"] == "both"
    # both có tight_code riêng là 3 nên khác dữ liệu với money cùng seed (chốt 20)
    assert generate(cfg, 2).votes != generate(_cfg("D3", score="strong", tight="money"), 2).votes


@pytest.mark.parametrize(("config", "seed"), BOTH, ids=[instance_id(c, s) for c, s in BOTH])
def test_both_budget_tight(config, seed):
    inst = generate(config, seed)
    assert type(inst.budget) is int and inst.budget % 1000 == 0
    P = build_problem(inst)
    money, gram = _used(P, greedy(P)["levels"])
    # Hai giới hạn cùng có tác dụng: sức ăn gần đầy, và nghiệm khi bỏ ràng buộc tiền thì vượt tiền
    assert gram / P.cap_gram >= 0.9
    assert money / P.cap_money >= 0.7  # đo 30 bộ: nhỏ nhất 0,702 (rand), ghi ở PR #23
    P_free = build_problem(inst, budget=inst.pot_price + NO_MONEY_LIMIT)
    money_free, _ = _used(P_free, greedy(P_free)["levels"])
    assert money_free > P.cap_money


def test_invalid_config():
    with pytest.raises(ValueError):
        generate(_cfg(score="hard"), 1)


def test_dataset_configs_counts():
    counts = Counter(c["dataset"] for c, _ in dataset_configs())
    assert counts == {"D1": 30, "D2": 150, "D3": 60}
    assert len(dataset_configs(both=True)) == 30
    assert all(c["tight"] == "both" and c["dataset"] == "D3" for c, _ in dataset_configs(both=True))
    names = [instance_id(c, s) for c, s in dataset_configs()]
    assert len(names) == len(set(names))


def test_make_datasets_files(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    try:
        main([])
    except NotImplementedError:
        pytest.skip("chờ save_instance_json (#11)")
    files = sorted((tmp_path / "data" / "instances").glob("*.json"))
    assert Counter(f.name[:2] for f in files) == {"D1": 30, "D2": 150, "D3": 60}
    pattern = re.compile(r"^D[123]_n\d+_p\d+_(rand|weak|strong)_(base|money|gram)_s\d+\.json$")
    assert all(pattern.match(f.name) for f in files)
    first = {f.name: f.read_bytes() for f in files}
    main([])
    assert {f.name: f.read_bytes() for f in files} == first


def test_both_count(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    main(["--both"])
    files = sorted((tmp_path / "data" / "instances").glob("*.json"))
    assert len(files) == 30
    pattern = re.compile(r"^D3_n40_p10_(rand|weak|strong)_both_s([1-9]|10)\.json$")
    assert all(pattern.match(f.name) for f in files)
    first = {f.name: f.read_bytes() for f in files}
    main(["--both"])
    assert {f.name: f.read_bytes() for f in files} == first


# ---- experiments/compute_opt.py (P6-E2, #24) ----


@pytest.fixture
def opt_solver(monkeypatch):
    """solve_reference thật khi #18 đã vào main; chưa có thì thay bằng A* (bài mẫu A* chắc chắn tối ưu)."""
    menu = load_menu("data/menu_demo.csv")
    probe = build_problem(load_preset("data/presets_demo.json", "ban_4_nguoi", menu))
    try:
        solve_reference(probe, time_limit=10)
    except NotImplementedError:
        def fake(P, time_limit=120):
            res = astar(P)
            return {"levels": res["levels"], "value": res["value"], "status": "Optimal", "proven": True}

        monkeypatch.setattr(compute_opt, "solve_reference", fake)
    return menu


def _write_presets(folder, menu, dataset=None):
    folder.mkdir()
    for name in ("ban_4_nguoi", "ban_10_nguoi"):
        inst = load_preset("data/presets_demo.json", name, menu)
        if dataset:
            inst = dataclasses.replace(inst, meta={**inst.meta, "dataset": dataset})
        save_instance_json(inst, str(folder / f"{name}.json"))


def _opt(tmp_path, check, out="opt.csv"):
    compute_opt.main(["--instances", str(tmp_path / "inst"), "--out", str(tmp_path / out), "--check", check])
    return _read(tmp_path / out)


def _read(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def test_compute_opt_presets(tmp_path, opt_solver):
    _write_presets(tmp_path / "inst", opt_solver)
    rows = {r["instance_id"]: r for r in _opt(tmp_path, "all")}
    with open(tmp_path / "opt.csv", encoding="utf-8") as f:
        assert f.readline().rstrip("\n").split(",") == compute_opt.COLUMNS
    assert float(rows["ban_4_nguoi"]["opt"]) == pytest.approx(295, abs=1e-6)
    assert float(rows["ban_10_nguoi"]["opt"]) == pytest.approx(1089, abs=1e-6)
    assert rows["ban_4_nguoi"]["n_vars"] == "491" and rows["ban_10_nguoi"]["n_vars"] == "1415"
    assert all(r["opt_proven"] == "True" and r["r"] == "0.6" for r in rows.values())
    assert all(r["solver"] == "pulp_cbc" for r in rows.values())


def test_compute_opt_extra_r_for_d3(tmp_path, opt_solver):
    _write_presets(tmp_path / "inst", opt_solver, dataset="D3")
    rows = _opt(tmp_path, "none")
    assert sorted((r["instance_id"], r["r"]) for r in rows) == [
        (name, r) for name in ("ban_10_nguoi", "ban_4_nguoi") for r in ("0.5", "0.6", "0.7", "0.8")]
    by_r = {r["r"]: float(r["opt"]) for r in rows if r["instance_id"] == "ban_4_nguoi"}
    assert by_r["0.5"] < by_r["0.6"] < by_r["0.7"] < by_r["0.8"]  # r lớn thì đĩa sau giữ nhiều điểm hơn


def test_compute_opt_overwrite(tmp_path, opt_solver):
    _write_presets(tmp_path / "inst", opt_solver)
    (tmp_path / "out").mkdir()
    first = _opt(tmp_path, "none", out="out/opt.csv")
    second = _opt(tmp_path, "none", out="out/opt.csv")
    drop = [{k: v for k, v in r.items() if k != "solver_time_s"} for r in first]
    assert drop == [{k: v for k, v in r.items() if k != "solver_time_s"} for r in second]
    assert [p.name for p in (tmp_path / "out").iterdir()] == ["opt.csv"]  # không sót file tạm


def test_compute_opt_mismatch_exits(tmp_path, opt_solver, monkeypatch):
    _write_presets(tmp_path / "inst", opt_solver)
    real = compute_opt.astar

    def off_by_one(P, **kw):
        res = real(P, **kw)
        return {**res, "value": res["value"] - 1}

    monkeypatch.setattr(compute_opt, "astar", off_by_one)
    with pytest.raises(SystemExit):
        _opt(tmp_path, "all")
    assert len(_read(tmp_path / "opt.csv")) == 2  # opt.csv vẫn ghi đủ trước khi thoát
