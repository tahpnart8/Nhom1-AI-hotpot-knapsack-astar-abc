"""Test A* (P3-B1). Bài dựng tay chạy ngay; test dùng bàn mẫu chờ build_problem (#12) vào main."""

import dataclasses
import itertools
import math
import random
from array import array

import pytest

import hotpot.astar as astar_module

from hotpot.astar import _build_prefix, _frac_linear, _frac_prefix, _step_lists, astar, root_upper_bound
from hotpot.data import Dish, load_menu, load_preset
from hotpot.model import DishLevels, Problem, build_problem, check_feasible

R = 0.6


# ---------- dựng bài bằng tay theo docs/01 mục 3 (không gọi model vì #12 chưa có) ----------

def _cost(d: Dish, s: int) -> int:
    return (s // 2) * d.price + (s % 2) * d.hp if d.half else s * d.price


def _gram(d: Dish, s: int) -> float:
    return (s / 2 if d.half else s) * d.g


def _value(d: Dish, s: int, V: int, r: float = R) -> float:
    q = s / 2 if d.half else float(s)
    u, k = 0.0, 0
    while q - k >= 1:
        u += r**k
        k += 1
    return V * (u + (q - k) * r**k)


def _levels(d: Dish, V: int, T: int) -> DishLevels:
    return DishLevels(
        dish=d,
        V=V,
        m=0,
        T=T,
        c=[_cost(d, t) for t in range(T + 1)],
        g=[_gram(d, t) for t in range(T + 1)],
        v=[_value(d, t, V) for t in range(T + 1)],
        step_c=min(d.hp, d.price - d.hp) if d.half else d.price,
        step_g=d.g / 2 if d.half else d.g,
    )


def _problem(dishes: list[DishLevels], cap_money: int, cap_gram: float) -> Problem:
    return Problem(
        dishes=dishes,
        cap_money=cap_money,
        cap_gram=cap_gram,
        cap_money0=cap_money,
        cap_gram0=cap_gram,
        forced_value=0.0,
        budget=cap_money,
        infeasible=cap_money < 0 or cap_gram < 0,
        r=R,
    )


DISH_A = Dish("a", "Món A", "Bò", 100000, 200.0, True, 55000)  # step_c 45.000, step_g 100
DISH_B = Dish("b", "Món B", "Rau", 40000, 250.0, False, 0)  # step_c 40.000, step_g 250


def _small_problem() -> Problem:
    # A: v = 0, 10, 20, 26, 32 (dv 10, 10, 6, 6); B: v = 0, 10, 16 (dv 10, 6)
    return _problem([_levels(DISH_A, 20, 4), _levels(DISH_B, 10, 2)], 200000, 500.0)


# ---------- cận ----------

def test_frac_linear_bo_qua_tang_nho_hon_k():
    ks, vs, ws = [0, 1, 1], [10.0, 6.0, 4.0], [100.0, 100.0, 100.0]
    assert _frac_linear(ks, vs, ws, 0, 250.0) == pytest.approx(18.0)
    assert _frac_linear(ks, vs, ws, 1, 150.0) == pytest.approx(8.0)
    assert _frac_linear(ks, vs, ws, 2, 1000.0) == 0.0


def test_root_upper_bound_ba_kieu_can_tinh_tay():
    P = _small_problem()
    # gam: A1..A4 (400 g, 32 điểm) rồi 100/250 của B1 -> 36
    assert root_upper_bound(P, "gram") == pytest.approx(36.0, abs=1e-6)
    # tiền: B1, A1, A2, B2 (165.000, 36 điểm) rồi 30.000/45.000 của A3 -> 40
    assert root_upper_bound(P, "money") == pytest.approx(40.0, abs=1e-6)
    assert root_upper_bound(P) == pytest.approx(36.0, abs=1e-6)


def test_root_upper_bound_khong_sua_problem():
    P = _small_problem()
    before = [list(x.v) for x in P.dishes]
    root_upper_bound(P)
    assert [x.dish.id for x in P.dishes] == ["a", "b"]
    assert [list(x.v) for x in P.dishes] == before


def test_root_upper_bound_khong_hop_le():
    with pytest.raises(ValueError):
        root_upper_bound(_small_problem(), "abc")


# ---------- vòng lặp A* ----------

def _random_problem(seed: int, n: int = 4) -> Problem:
    """Bài nhỏ ngẫu nhiên: 2 người (300 + 450 g), V = 10 hoặc 20 mỗi người, trần S như docs/01 mục 4."""
    rng = random.Random(seed)
    cap_gram = 750.0
    cap_money = rng.randint(150, 400) * 1000
    dishes = []
    for j in range(n):
        price = rng.randint(3, 20) * 10000
        half = rng.random() < 0.5
        hp = math.floor(0.55 * price / 1000 + 0.5) * 1000 if half else 0
        d = Dish(f"d{j}", f"Món {j}", "Bò", price, float(rng.choice([100, 150, 200, 250])), half, hp)
        V = 10 * (rng.randint(1, 2) + rng.randint(1, 2))
        S = 0
        while _gram(d, S + 1) <= cap_gram + 1e-9 and _cost(d, S + 1) <= cap_money:
            S += 1
        dishes.append(_levels(d, V, S))
    return _problem(dishes, cap_money, cap_gram)


def _brute_force(P: Problem) -> float:
    best = 0.0
    for lv in itertools.product(*(range(x.T + 1) for x in P.dishes)):
        cost = sum(x.c[t] for x, t in zip(P.dishes, lv, strict=True))
        gram = sum(x.g[t] for x, t in zip(P.dishes, lv, strict=True))
        if cost <= P.cap_money + 1e-9 and gram <= P.cap_gram + 1e-9:
            best = max(best, sum(x.v[t] for x, t in zip(P.dishes, lv, strict=True)))
    return best


def _feasible(P: Problem, levels: list[int]) -> bool:
    """Kiểm độc lập từ món gốc, thay check_feasible cho tới khi #12 vào main."""
    if len(levels) != len(P.dishes):
        return False
    cost = sum(_cost(x.dish, t) for x, t in zip(P.dishes, levels, strict=True))
    gram = sum(_gram(x.dish, t) for x, t in zip(P.dishes, levels, strict=True))
    return all(0 <= t <= x.T for x, t in zip(P.dishes, levels, strict=True)) and (
        cost <= P.cap_money and gram <= P.cap_gram + 1e-9
    )


def _score(P: Problem, levels: list[int]) -> float:
    return sum(x.v[t] for x, t in zip(P.dishes, levels, strict=True))


def test_astar_bai_nho_tinh_tay():
    P = _small_problem()
    res = astar(P)
    assert set(res) == {
        "levels", "value", "status", "time_s", "nodes_expanded",
        "nodes_generated", "open_max", "upper_bound", "root_ub",
    }
    assert res["status"] == "optimal"
    assert res["value"] == pytest.approx(_brute_force(P), abs=1e-6)
    assert res["upper_bound"] == pytest.approx(res["value"], abs=1e-6)
    assert res["root_ub"] == pytest.approx(root_upper_bound(P), abs=1e-6)
    assert res["root_ub"] >= res["value"] - 1e-6
    assert _feasible(P, res["levels"])
    assert _score(P, res["levels"]) == pytest.approx(res["value"], abs=1e-6)


@pytest.mark.parametrize("seed", range(30))
def test_astar_trung_vet_can(seed):
    P = _random_problem(seed)
    opt = _brute_force(P)
    for bound in ("min", "gram", "money"):
        res = astar(P, bound=bound)
        assert res["status"] == "optimal"
        assert res["value"] == pytest.approx(opt, abs=1e-6)
        assert res["root_ub"] == pytest.approx(root_upper_bound(P, bound), abs=1e-6)
        assert res["root_ub"] >= opt - 1e-6
        assert _feasible(P, res["levels"])
        assert _score(P, res["levels"]) == pytest.approx(opt, abs=1e-6)


def test_astar_khong_co_mon():
    res = astar(_problem([], 100000, 300.0))
    assert res["status"] == "optimal"
    assert res["value"] == 0.0
    assert res["levels"] == []
    assert res["nodes_generated"] == 1
    assert res["nodes_expanded"] == 0


# ---------- incumbent ----------

@pytest.mark.parametrize("seed", range(10))
def test_astar_incumbent_bang_opt(seed):
    P = _random_problem(seed)
    opt = _brute_force(P)
    plain = astar(P)
    res = astar(P, incumbent=opt)
    # chốt 12: value = L, upper_bound = L, levels = []
    assert res["status"] == "incumbent_optimal"
    assert res["value"] == pytest.approx(opt, abs=1e-6)
    assert res["upper_bound"] == pytest.approx(opt, abs=1e-6)
    assert res["levels"] == []
    assert res["open_max"] <= plain["open_max"]
    assert res["root_ub"] == pytest.approx(plain["root_ub"], abs=1e-6)


@pytest.mark.parametrize("seed", range(10))
def test_astar_incumbent_thap_hon_opt(seed):
    P = _random_problem(seed)
    opt = _brute_force(P)
    res = astar(P, incumbent=opt - 5)
    assert res["status"] == "optimal"
    assert res["value"] == pytest.approx(opt, abs=1e-6)
    assert _feasible(P, res["levels"])


def test_astar_incumbent_cao_hon_can_goc():
    P = _small_problem()
    res = astar(P, incumbent=1000)
    assert res["status"] == "incumbent_optimal"
    assert res["nodes_generated"] == 1  # gốc vẫn được tạo nhưng không vào OPEN
    assert res["nodes_expanded"] == 0
    assert res["open_max"] == 0


# ---------- giới hạn nút sinh ra và thời gian ----------

def test_astar_node_limit_1():
    P = _small_problem()
    res = astar(P, node_limit=1)
    assert res["status"] == "limit"
    assert res["nodes_generated"] == 1
    assert res["nodes_expanded"] == 0
    assert res["value"] == 0.0
    assert res["levels"] == [0] * len(P.dishes)
    assert res["upper_bound"] == pytest.approx(res["root_ub"], abs=1e-6)


@pytest.mark.parametrize("seed", range(5))
def test_astar_node_limit_nho(seed):
    P = _random_problem(seed, n=8)
    opt = astar(P)["value"]
    full = astar(P)["nodes_generated"]
    assert full > 10
    limit = full // 2
    res = astar(P, node_limit=limit)
    assert res["status"] == "limit"
    assert res["value"] == 0.0
    assert limit <= res["nodes_generated"] <= limit + max(x.T for x in P.dishes) + 1
    assert opt - 1e-6 <= res["upper_bound"] <= res["root_ub"] + 1e-6


def test_astar_time_limit_0():
    res = astar(_random_problem(0, n=8), time_limit=0)
    assert res["status"] == "limit"
    assert res["nodes_expanded"] == 0
    assert res["upper_bound"] == pytest.approx(res["root_ub"], abs=1e-6)


# ---------- bài vô nghiệm ----------

def test_astar_vo_nghiem():
    P = _problem([_levels(DISH_A, 20, 0), _levels(DISH_B, 10, 0)], -88000, 500.0)
    assert P.infeasible
    res = astar(P)
    assert res["status"] == "infeasible"
    assert res["value"] == 0.0
    assert res["levels"] == []
    assert res["upper_bound"] == 0.0
    assert res["root_ub"] == 0.0
    assert res["nodes_generated"] == res["nodes_expanded"] == res["open_max"] == 0
    assert root_upper_bound(P) == 0.0
    for bound in ("gram", "money"):
        assert astar(P, bound=bound)["status"] == "infeasible"
        assert root_upper_bound(P, bound) == 0.0


def test_astar_bound_khong_hop_le():
    with pytest.raises(ValueError):
        astar(_small_problem(), bound="abc")


def test_astar_ngan_sach_vua_het():
    # cap_money = 0: chỉ đơn rỗng hợp lệ
    P = _problem([_levels(DISH_A, 20, 0), _levels(DISH_B, 10, 0)], 0, 500.0)
    res = astar(P)
    assert res["status"] == "optimal"
    assert res["value"] == 0.0
    assert res["root_ub"] == 0.0
    assert res["levels"] == [0, 0]


# ---------- cận admissible trên đường tới nghiệm tối ưu (docs/02 mục 6) ----------

def _check_subsets_admissible(P: Problem, levels: list[int], opt: float, rng: random.Random, n: int):
    """Cố định một tập con món ở mức tối ưu; điểm đã cố định + cận gốc phần còn lại phải >= OPT."""
    D = len(P.dishes)
    min_slack = math.inf
    for _ in range(n):
        fixed = set(rng.sample(range(D), rng.randint(0, D)))
        rest = [x for i, x in enumerate(P.dishes) if i not in fixed]
        sub = dataclasses.replace(
            P,
            dishes=rest,
            cap_money=P.cap_money - sum(P.dishes[i].c[levels[i]] for i in fixed),
            cap_gram=P.cap_gram - sum(P.dishes[i].g[levels[i]] for i in fixed),
        )
        done = sum(P.dishes[i].v[levels[i]] for i in fixed)
        slack = done + root_upper_bound(sub) - opt
        assert slack >= -1e-6
        min_slack = min(min_slack, slack)
    return min_slack


@pytest.mark.parametrize("seed", range(5))
def test_can_admissible_tap_con_bai_nho(seed):
    P = _random_problem(seed, n=8)
    res = astar(P)
    _check_subsets_admissible(P, res["levels"], res["value"], random.Random(seed), 50)


# ---------- bàn mẫu (chờ load_menu, load_preset, build_problem của #11, #12) ----------

def _demo(name: str, budget: int | None = None, r: float | None = None):
    try:
        menu = load_menu("data/menu_demo.csv")
        inst = load_preset("data/presets_demo.json", name, menu)
        if r is not None:
            inst.r = r
        return inst, build_problem(inst, budget)
    except NotImplementedError:
        pytest.skip("Chờ load_menu, load_preset, build_problem (#11, #12) vào main")


B4, B10 = "ban_4_nguoi", "ban_10_nguoi"


@pytest.mark.parametrize(
    "name, opt, root, n_dishes", [(B4, 295, 305, 30), (B10, 1089, 1092.3, 34)]
)
def test_astar_ban_mau_toi_uu(name, opt, root, n_dishes):
    inst, P = _demo(name)
    res = astar(P)
    assert res["status"] == "optimal"
    assert res["value"] == pytest.approx(opt, abs=1e-6)
    assert res["upper_bound"] == pytest.approx(opt, abs=1e-6)
    assert res["root_ub"] == pytest.approx(root, abs=1e-6)
    assert len(res["levels"]) == n_dishes
    assert check_feasible(inst, P, res["levels"])
    assert _score(P, res["levels"]) == pytest.approx(opt, abs=1e-6)


@pytest.mark.parametrize(
    "name, budget, ub_min, ub_gram, ub_money",
    [
        (B4, None, 305, 305, 386.25),
        (B10, None, 1092.3, 1092.3, 1383.6377777777778),
        (B4, 300_000, 81.93548387096774, 261.5, 81.93548387096774),
    ],
)
def test_root_upper_bound_ban_mau(name, budget, ub_min, ub_gram, ub_money):
    _, P = _demo(name, budget)
    expected = {"min": ub_min, "gram": ub_gram, "money": ub_money}
    for bound, value in expected.items():
        assert root_upper_bound(P, bound) == pytest.approx(value, abs=1e-6)
    assert root_upper_bound(P) == pytest.approx(min(ub_gram, ub_money), abs=1e-6)
    assert astar(P, node_limit=1)["root_ub"] == pytest.approx(ub_min, abs=1e-6)
    for bound in ("gram", "money"):
        assert astar(P, node_limit=1, bound=bound)["root_ub"] == pytest.approx(expected[bound], abs=1e-6)


@pytest.mark.parametrize("name, opt", [(B4, 295), (B10, 1089)])
def test_astar_ban_mau_incumbent(name, opt):
    _, P = _demo(name)
    plain = astar(P)
    res = astar(P, incumbent=opt)
    assert res["status"] == "incumbent_optimal"
    assert res["upper_bound"] == pytest.approx(opt, abs=1e-6)
    assert res["value"] == pytest.approx(opt, abs=1e-6)
    assert res["levels"] == []
    assert res["open_max"] < plain["open_max"]
    lower = astar(P, incumbent=opt - 5)
    assert lower["status"] == "optimal"
    assert lower["value"] == pytest.approx(opt, abs=1e-6)


def test_astar_ban_mau_node_limit_1():
    _, P = _demo(B4)
    res = astar(P, node_limit=1)
    assert res["status"] == "limit"
    assert (res["nodes_generated"], res["nodes_expanded"]) == (1, 0)
    assert res["upper_bound"] == pytest.approx(305, abs=1e-6)
    assert res["value"] == 0.0


@pytest.mark.parametrize("name, opt", [(B4, 295), (B10, 1089)])
def test_astar_ban_mau_node_limit_nho(name, opt):
    _, P = _demo(name)
    res = astar(P, node_limit=1000)
    assert res["status"] == "limit"
    assert res["value"] == 0.0
    assert 1000 <= res["nodes_generated"] <= 1000 + max(x.T for x in P.dishes) + 1
    assert opt - 1e-6 <= res["upper_bound"] <= res["root_ub"] + 1e-6


def test_astar_ban_mau_time_limit_0():
    _, P = _demo(B4)
    res = astar(P, time_limit=0)
    assert res["status"] == "limit"
    assert res["nodes_expanded"] == 0
    assert res["upper_bound"] == pytest.approx(res["root_ub"], abs=1e-6)


def test_astar_ban_mau_vo_nghiem():
    _, P = _demo(B4, 100_000)
    res = astar(P)
    assert res["status"] == "infeasible"
    assert res["value"] == 0.0
    assert res["nodes_generated"] == 0
    assert root_upper_bound(P) == 0.0


def test_astar_ngan_sach_bang_tien_noi():
    _, P = _demo(B4, 188_000)
    res = astar(P)
    assert res["status"] == "optimal"
    assert res["value"] == 0.0
    assert res["root_ub"] == 0.0
    assert res["levels"] == [0] * 30


@pytest.mark.parametrize("name, opt", [(B4, 295), (B10, 1089)])
def test_astar_bound_gram(name, opt):
    _, P = _demo(name)
    res = astar(P, bound="gram")
    assert res["status"] == "optimal"
    assert res["value"] == pytest.approx(opt, abs=1e-6)


@pytest.mark.parametrize("budget, opt", [(300_000, 70), (600_000, 200.2)])
def test_astar_bound_money(budget, opt):
    _, P = _demo(B4, budget)
    for bound in ("money", "min"):
        res = astar(P, bound=bound)
        assert res["status"] == "optimal"
        assert res["value"] == pytest.approx(opt, abs=1e-6)


@pytest.mark.parametrize(
    "name, budget, r, opt, root",
    [(B4, None, 1.0, 405, 415), (B10, 3_600_000, None, 1091.4, 1092.3)],
)
def test_astar_mo_hinh_khac(name, budget, r, opt, root):
    inst, P = _demo(name, budget, r)
    res = astar(P)
    assert res["status"] == "optimal"
    assert res["value"] == pytest.approx(opt, abs=1e-6)
    assert res["root_ub"] == pytest.approx(root, abs=1e-6)
    assert check_feasible(inst, P, res["levels"])


def test_can_admissible_tap_con_ban_mau():
    _, P = _demo(B4)
    res = astar(P)
    _check_subsets_admissible(P, res["levels"], 295, random.Random(0), 50)


# ---------- cận prefix theo tầng (P3-B2) ----------

def _tables_python(ks, vs, ws, n_tiers):
    """Bảng chuẩn bằng vòng Python tuần tự, như spec P3-B2 mục 1."""
    out = []
    for k in range(n_tiers):
        ix = [i for i in range(len(ks)) if ks[i] >= k]
        cw, cv = [0.0], [0.0]
        for i in ix:
            cw.append(cw[-1] + ws[i])
            cv.append(cv[-1] + vs[i])
        out.append((cw, cv, ix))
    return out


def test_prefix_bang_numpy_trung_bit():
    _, P = _demo(B10)
    D = len(P.dishes)
    _, g_steps, c_steps = _step_lists(P)
    for ks, vs, ws in (g_steps, c_steps):
        got = _build_prefix(ks, vs, ws, D + 1)
        want = _tables_python(ks, vs, ws, D + 1)
        assert len(got) == D + 1
        for (cw, cv, ix), (wcw, wcv, wix) in zip(got, want, strict=True):
            assert len(cw) == len(cv) == len(ix) + 1
            assert cw.tobytes() == array("d", wcw).tobytes()
            assert cv.tobytes() == array("d", wcv).tobytes()
            assert list(ix) == wix


def _steps_va_bang(name: str):
    """Với mỗi tài nguyên (gam, tiền): danh sách bước, các bảng tầng và trần cap."""
    _, P = _demo(name)
    D = len(P.dishes)
    _, g_steps, c_steps = _step_lists(P)
    for steps, cap_max in ((g_steps, P.cap_gram), (c_steps, P.cap_money)):
        yield steps, _build_prefix(*steps, D + 1), D, cap_max


@pytest.mark.parametrize("name", [B4, B10])
def test_prefix_trung_tuyen_tinh_ngau_nhien(name):
    rng = random.Random(1)
    for (ks, vs, ws), tables, D, cap_max in _steps_va_bang(name):
        cases = [(rng.randint(0, D), float(rng.randint(0, int(cap_max)))) for _ in range(2000)]
        cases += [(rng.randint(0, D), rng.uniform(0, cap_max)) for _ in range(2000)]
        cases += [(k, -1e-10) for k in range(D + 1)]
        for k, cap in cases:
            assert _frac_prefix(tables[k], vs, ws, cap) == _frac_linear(ks, vs, ws, k, cap)


@pytest.mark.parametrize("name", [B4, B10])
def test_prefix_trung_tuyen_tinh_tai_bien(name):
    for (ks, vs, ws), tables, D, _ in _steps_va_bang(name):
        for k in range(D + 1):
            cw = tables[k][0]
            for cap in [*cw, 0.0, cw[-1], cw[-1] + 1]:
                assert _frac_prefix(tables[k], vs, ws, cap) == _frac_linear(ks, vs, ws, k, cap)


# (bàn, incumbent, bound) -> (mở rộng, sinh ra, OPEN lớn nhất, trạng thái); đo trên bản P3-B1 ở main
_SO_NUT = {
    (B4, None, "min"): (3392, 12514, 9122, "optimal"),
    (B4, None, "gram"): (4671, 14499, 9828, "optimal"),
    (B4, 295, "min"): (3311, 3311, 698, "incumbent_optimal"),
    (B4, 295, "gram"): (4545, 4545, 789, "incumbent_optimal"),
    (B10, None, "min"): (5001, 30047, 25046, "optimal"),
    (B10, None, "gram"): (5152, 30316, 25164, "optimal"),
    (B10, 1074.6, "min"): (5001, 16805, 11804, "optimal"),
    (B10, 1074.6, "gram"): (5152, 17034, 11882, "optimal"),
    (B10, 1089, "min"): (4964, 4964, 292, "incumbent_optimal"),
    (B10, 1089, "gram"): (5103, 5103, 297, "incumbent_optimal"),
}


@pytest.mark.parametrize("key", list(_SO_NUT))
def test_so_nut_khong_doi(key):
    name, incumbent, bound = key
    _, P = _demo(name)
    res = astar(P, incumbent=incumbent, bound=bound)
    expanded, generated, open_max, status = _SO_NUT[key]
    assert (res["nodes_expanded"], res["nodes_generated"], res["open_max"]) == (expanded, generated, open_max)
    assert res["status"] == status
    opt = 295 if name == B4 else 1089
    assert res["value"] == pytest.approx(opt, abs=1e-6)
    assert res["upper_bound"] == pytest.approx(opt, abs=1e-6)
    assert res["root_ub"] == pytest.approx(305 if name == B4 else 1092.3, abs=1e-6)


@pytest.mark.parametrize("key", [(B4, None, "min"), (B4, 295, "gram"), (B10, 1089, "min")])
def test_du_phong_tuyen_tinh(key, monkeypatch):
    name, incumbent, bound = key
    _, P = _demo(name)
    prefix = astar(P, incumbent=incumbent, bound=bound)
    monkeypatch.setattr(astar_module, "_PREFIX_LIMIT", 0)  # buộc dùng _frac_linear
    linear = astar(P, incumbent=incumbent, bound=bound)
    for field in ("levels", "value", "status", "upper_bound", "root_ub",
                  "nodes_expanded", "nodes_generated", "open_max"):
        assert linear[field] == prefix[field]
    assert root_upper_bound(P, bound) == prefix["root_ub"]
