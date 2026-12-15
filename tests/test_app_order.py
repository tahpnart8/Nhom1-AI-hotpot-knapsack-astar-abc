"""Test khối 5 Đơn gọi đề xuất (module D, P7-D3, issue #29)."""

from __future__ import annotations

import json
from pathlib import Path

from app_ui import order, state

FIXTURE = json.loads((Path(__file__).parent / "fixtures" / "expected_demo.json").read_text(encoding="utf-8"))


def table_ss(name: str) -> dict:
    """Trạng thái như st.session_state sau khi nạp bàn mẫu `ban_4_nguoi` hay `ban_10_nguoi`."""
    new = state.preset_state(name)
    assert new is not None
    return {**state.default_state(), **new}


def table_inst(name: str, **over):
    ss = {**table_ss(name), **over}
    return order.build_instance(ss, state.get_menu(), state.get_broths())


# ---- khoá đóng băng ----


def test_freeze_inputs_stable():
    ss = table_ss("ban_10_nguoi")
    ss["pins"] = {"bo2": 1, "tb1": 2}
    ss["bans"] = {"bo3", "he1"}
    base = order.freeze_inputs(ss)

    same = dict(ss)
    same["votes"] = {n: dict(reversed(list(v.items()))) for n, v in reversed(list(ss["votes"].items()))}
    same["pins"] = {"tb1": 2, "bo2": 1}
    same["bans"] = {"he1", "bo3"}
    assert order.freeze_inputs(same) == base

    assert order.freeze_inputs({**ss, "decay": 0.8}) != base
    assert order.freeze_inputs({**ss, "mode": "abc"}) != base
    assert order.freeze_inputs({**ss, "pins": {**ss["pins"], "bo1": 2}}) != base
    assert order.freeze_inputs({**ss, "bans": ss["bans"] | {"hs1"}}) != base
    assert order.freeze_inputs({**ss, "menu_source": "that"}) != base
    # phiếu 0 không ảnh hưởng khoá
    first = ss["members"][0]["name"]
    zero = {**ss, "votes": {**ss["votes"], first: {**ss["votes"][first], "zz9": 0}}}
    assert order.freeze_inputs(zero) == base


def test_build_instance_copies_state():
    ss = table_ss("ban_10_nguoi")
    ss["pins"] = {"bo2": 1}
    ss["bans"] = {"bo3"}
    inst = order.build_instance(ss, state.get_menu(), state.get_broths())
    assert inst.pot_price == 356_000 and inst.budget == 3_000_000 and len(inst.appetites_g) == 10
    assert sum(inst.appetites_g) == 4650 and inst.r == 0.6
    inst.pins["x"] = 1
    inst.bans.add("y")
    assert "x" not in ss["pins"] and "y" not in ss["bans"]
