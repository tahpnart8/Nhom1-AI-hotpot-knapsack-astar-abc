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

@pytest.mark.parametrize("mode", ["abc", "astar"])
def test_vo_nghiem(mode):
    _, P = _infeasible_problem()
    res = solve(P, mode)
    assert set(res) == KEYS
    assert res["status"] == "infeasible" and res["levels"] == [] and res["value"] == 0


def test_mode_la():
    _, P = _demo(B4)
    with pytest.raises(ValueError):
        solve(P, "xyz")
