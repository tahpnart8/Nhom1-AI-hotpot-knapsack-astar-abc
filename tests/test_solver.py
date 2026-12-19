"""Test ba chế độ giải solve (docs/04 mục 1, docs/12 chốt 33 đến 36, spec issue #21)."""

from __future__ import annotations

import pytest

import hotpot.solver as solver
from hotpot.astar import astar as real_astar
from hotpot.data import load_menu, load_preset
from hotpot.model import build_problem, check_feasible
from hotpot.solver import solve

KEYS = {"levels", "value", "status", "time_s", "U", "ratio", "mode", "forced_value", "abc", "astar"}
B4, B10 = "ban_4_nguoi", "ban_10_nguoi"
OPT = {B4: 295, B10: 1089}
ROOT_UB = {B4: 305, B10: 1092.3}


def _demo(name: str, budget: int | None = None):
    inst = load_preset("data/presets_demo.json", name, load_menu("data/menu_demo.csv"))
    return inst, build_problem(inst, budget)


def _infeasible_problem():
    inst, _ = _demo(B4)
    P = build_problem(inst, 1)  # ngân sách 1 đồng không đủ tiền nồi
    assert P.infeasible
    return inst, P


# ---------- chế độ abc ----------

@pytest.mark.parametrize("name", [B4, B10])
def test_abc_mode_khoa_va_hop_le(name):
    inst, P = _demo(name)
    res = solve(P, "abc")
    assert set(res) == KEYS
    assert res["mode"] == "abc" and res["astar"] is None and res["abc"]["status"] != "infeasible"
    assert check_feasible(inst, P, res["levels"])
    assert res["U"] == pytest.approx(ROOT_UB[name], abs=1e-6)
    assert res["forced_value"] == pytest.approx(P.forced_value)
    assert res["time_s"] == pytest.approx(res["abc"]["time_s"])


def test_abc_mode_status_theo_can_goc():
    _, P = _demo(B4)
    res = solve(P, "abc")
    expected = "proved" if res["value"] >= res["U"] - 1e-6 else "bound_root"
    assert res["status"] == expected
    assert res["value"] <= res["U"] + 1e-6


def test_abc_mode_cung_seed_cung_ket_qua():
    _, P = _demo(B4)
    a, b = solve(P, "abc"), solve(P, "abc")
    assert a["levels"] == b["levels"] and a["value"] == b["value"]


def test_abc_mode_dung_mcn_va_seed(monkeypatch):
    _, P = _demo(B4)
    seen = []
    from hotpot.abc_colony import abc as real_abc

    def spy(P, **kw):
        seen.append(kw)
        return real_abc(P, **kw)

    monkeypatch.setattr(solver, "abc", spy)
    solve(P, "abc")
    solve(P, "abc", quick=True)
    assert [(k["MCN"], k["seed"]) for k in seen] == [(150, 1), (60, 1)]


# ---------- chế độ astar ----------

@pytest.mark.parametrize("name", [B4, B10])
def test_astar_mode_toi_uu(name):
    inst, P = _demo(name)
    res = solve(P, "astar")
    assert set(res) == KEYS
    assert res["status"] == "proved" and res["mode"] == "astar" and res["abc"] is None
    assert res["value"] == pytest.approx(OPT[name], abs=1e-6)
    assert res["U"] == pytest.approx(OPT[name], abs=1e-6)
    assert res["ratio"] == pytest.approx(1.0, abs=1e-9)
    assert check_feasible(inst, P, res["levels"])
    assert res["astar"]["status"] == "optimal"


def test_astar_mode_chạm_gioi_han(monkeypatch):
    _, P = _demo(B10)
    monkeypatch.setattr(solver, "astar", lambda P, **kw: real_astar(P, **{**kw, "node_limit": 50}))
    res = solve(P, "astar")
    assert res["status"] == "astar_limit"
    assert res["ratio"] is None
    assert res["astar"]["status"] == "limit"
    assert res["U"] >= OPT[B10] - 1e-6


@pytest.mark.parametrize("quick, tl, nl", [(False, 3.0, 2_500_000), (True, 0.2, 300_000)])
def test_limits_passed_to_astar_mode_astar(monkeypatch, quick, tl, nl):
    _, P = _demo(B4)
    seen = {}

    def spy(P, **kw):
        seen.update(kw)
        return real_astar(P, **kw)

    monkeypatch.setattr(solver, "astar", spy)
    solve(P, "astar", quick=quick)
    assert (seen["time_limit"], seen["node_limit"]) == (tl, nl)


# ---------- bài vô nghiệm, mode lạ ----------

@pytest.mark.parametrize("mode", ["abc", "astar", "auto"])
def test_vo_nghiem(mode, monkeypatch):
    _, P = _infeasible_problem()

    def boom(*a, **kw):
        raise AssertionError("không được chạy thuật toán trên bài vô nghiệm")

    monkeypatch.setattr(solver, "abc", boom)
    monkeypatch.setattr(solver, "astar", boom)
    res = solve(P, mode)
    assert set(res) == KEYS
    assert res["status"] == "infeasible" and res["levels"] == [] and res["value"] == 0.0
    assert res["U"] == 0.0 and res["ratio"] is None and res["abc"] is None and res["astar"] is None
    assert res["mode"] == mode and res["time_s"] >= 0


def test_mode_la():
    _, P = _demo(B4)
    with pytest.raises(ValueError):
        solve(P, "xyz")


# ---------- chế độ auto ----------

def _abc_don_trong(P, **kw):
    return {"levels": [0] * len(P.dishes), "value": 0.0, "status": "ok", "time_s": 0.0}


@pytest.mark.parametrize("name", [B4, B10])
def test_auto_ket_cuc_proved(name):
    inst, P = _demo(name)
    res = solve(P, "auto")
    assert set(res) == KEYS
    assert res["mode"] == "auto" and res["status"] == "proved"
    assert res["value"] == pytest.approx(OPT[name], abs=1e-6)
    assert res["U"] == pytest.approx(OPT[name], abs=1e-6)
    assert res["ratio"] == pytest.approx(1.0, abs=1e-9)
    assert check_feasible(inst, P, res["levels"])
    assert res["abc"] is not None and res["astar"] is not None
    assert res["time_s"] == pytest.approx(res["abc"]["time_s"] + res["astar"]["time_s"])


def test_auto_incumbent_optimal_gia_lap(monkeypatch):
    # chốt 12: A* hết OPEN không vượt được L thì levels = [], solve phải lấy đơn của ABC
    inst, P = _demo(B4)
    ab = solver.abc(P, MCN=150, seed=1)
    fake = {"levels": [], "value": ab["value"], "status": "incumbent_optimal", "time_s": 0.0,
            "upper_bound": ab["value"]}
    monkeypatch.setattr(solver, "astar", lambda P, **kw: fake)
    res = solve(P, "auto")
    assert res["status"] == "proved" and res["levels"] == ab["levels"] and res["levels"]
    assert res["value"] == ab["value"] and res["U"] == ab["value"]
    assert check_feasible(inst, P, res["levels"])


def test_auto_incumbent_optimal_that():
    # đưa incumbent đúng bằng tối ưu: A* thật phải hết OPEN và trả levels = []
    _, P = _demo(B4)
    res = real_astar(P, incumbent=295)
    assert res["status"] == "incumbent_optimal" and res["levels"] == []


def test_auto_tim_duoc_don_tot_hon(monkeypatch):
    _, P = _demo(B4)
    best = real_astar(P)
    monkeypatch.setattr(solver, "abc", _abc_don_trong)
    res = solve(P, "auto")
    assert res["status"] == "proved"
    assert res["levels"] == best["levels"] and res["value"] == pytest.approx(295, abs=1e-6)
    assert res["U"] == pytest.approx(res["value"])
    assert res["astar"]["status"] == "optimal"


def test_auto_cham_gioi_han_thanh_bound(monkeypatch):
    inst, P = _demo(B10)
    monkeypatch.setattr(solver, "astar", lambda P, **kw: real_astar(P, **{**kw, "node_limit": 50}))
    res = solve(P, "auto")
    assert res["status"] == "bound"
    assert res["levels"] == res["abc"]["levels"] and res["value"] == res["abc"]["value"]
    assert res["U"] >= res["value"] - 1e-6 and res["U"] >= OPT[B10] - 1e-6
    assert 0 < res["ratio"] <= 1 + 1e-9
    assert check_feasible(inst, P, res["levels"])


def test_auto_ratio_cong_phan_ghim():
    _, P = _demo(B4)
    res = solve(P, "auto")
    expected = (res["value"] + P.forced_value) / (res["U"] + P.forced_value)
    assert res["ratio"] == pytest.approx(expected)


@pytest.mark.parametrize("quick, tl, nl", [(False, 1.5, 1_500_000), (True, 0.15, 200_000)])
def test_limits_passed_to_astar_mode_auto(monkeypatch, quick, tl, nl):
    _, P = _demo(B4)
    seen = {}

    def spy(P, **kw):
        seen.update(kw)
        return real_astar(P, **kw)

    monkeypatch.setattr(solver, "astar", spy)
    solve(P, "auto", quick=quick)
    assert (seen["time_limit"], seen["node_limit"]) == (tl, nl)
    assert "incumbent" in seen


def test_auto_cung_seed_cung_ket_qua():
    _, P = _demo(B10)
    a, b = solve(P, "auto"), solve(P, "auto")
    assert a["levels"] == b["levels"] and a["value"] == b["value"] and a["status"] == b["status"]


def test_ratio_co_ghim_va_chan_tren_1():
    # JS dòng 419: min(1, (value + forced) / (U + forced)) khi U > 0
    import dataclasses

    _, P = _demo(B4)
    P = dataclasses.replace(P, forced_value=40.0)
    res = solve(P, "abc")
    assert res["forced_value"] == 40.0
    assert res["ratio"] == pytest.approx(min(1.0, (res["value"] + 40.0) / (res["U"] + 40.0)))
    assert res["ratio"] > res["value"] / res["U"]  # ghim kéo tỉ lệ lên


# ---------- đối chứng KB7: mốc L từ tham lam (solve_greedy_auto) ----------


def _small_d3(n, seed):
    from experiments.generator import generate

    inst = generate({"dataset": "D3", "n": n, "people": 4, "score": "strong", "tight": "money"}, seed)
    return inst, build_problem(inst)


def _cases():
    yield _demo(B4)
    yield _demo(B10)
    for seed in (1, 2):
        yield _small_d3(12, seed)


def _best(res, L):
    return res["value"] if res["status"] == "optimal" else L


def test_moc_l_khong_doi_tap_nut_mo_rong():
    """L ≤ OPT nên không đổi tập nút có F > OPT: cùng giá trị tối ưu, số nút mở rộng chỉ lệch do hoà điểm."""
    from hotpot.abc_colony import abc
    from hotpot.greedy import greedy

    for _, P in _cases():
        pure = real_astar(P)
        assert pure["status"] == "optimal"
        for L in (greedy(P)["value"], abc(P, seed=1)["value"]):
            res = real_astar(P, incumbent=L)
            assert res["status"] in ("optimal", "incumbent_optimal")
            assert _best(res, L) == pytest.approx(pure["value"])
            # chỉ bớt được nút hoà điểm F = OPT (khi L = OPT), không bao giờ mở rộng thêm
            assert 0.95 * pure["nodes_expanded"] <= res["nodes_expanded"] <= pure["nodes_expanded"]
            assert res["open_max"] <= pure["open_max"]


def test_greedy_auto_hop_le_va_toi_uu():
    for inst, P in _cases():
        res = solver.solve_greedy_auto(P)
        assert set(res) == KEYS and res["mode"] == "greedy_auto"
        assert res["status"] == "proved"
        assert check_feasible(inst, P, res["levels"])
        assert res["value"] == pytest.approx(real_astar(P)["value"])
    inst, P = _demo(B10)
    assert solver.solve_greedy_auto(P)["value"] == pytest.approx(OPT[B10])


def test_greedy_auto_bound_van_tra_don_tham_lam(monkeypatch):
    from hotpot.greedy import greedy

    monkeypatch.setattr(solver, "ASTAR_LIMITS", {**solver.ASTAR_LIMITS, "auto": ((1.5, 50), (0.15, 50))})
    inst, P = _demo(B10)
    res = solver.solve_greedy_auto(P)
    assert res["status"] == "bound"
    assert res["value"] == pytest.approx(greedy(P)["value"])
    assert check_feasible(inst, P, res["levels"])
    assert res["U"] >= res["value"]


def test_greedy_auto_vo_nghiem():
    _, P = _infeasible_problem()
    assert solver.solve_greedy_auto(P)["status"] == "infeasible"
