"""Test bộ sinh dữ liệu thực nghiệm (docs/06 mục 3, docs/12 chốt 2, 18–23)."""

import re
from collections import Counter

import pytest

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
from hotpot.data import save_instance_json
from hotpot.greedy import greedy
from hotpot.model import build_problem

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
