"""Test khối 5 Đơn gọi đề xuất (module D, P7-D3, issue #29)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from app_ui import order, state
from hotpot.model import build_problem

APP = str(Path(__file__).resolve().parent.parent / "app.py")

FIXTURE = json.loads((Path(__file__).parent / "fixtures" / "expected_demo.json").read_text(encoding="utf-8"))


def table_ss(name: str) -> dict:
    """Trạng thái như st.session_state sau khi nạp bàn mẫu `ban_4_nguoi` hay `ban_10_nguoi`."""
    new = state.preset_state(name)
    assert new is not None
    return {**state.default_state(), **new}


def table_inst(name: str, **over):
    ss = {**table_ss(name), **over}
    return order.build_instance(ss, state.get_menu(), state.get_broths())


def fixture_case(name: str):
    """(inst, P, res giả, levels_abs) từ nghiệm trong fixture, không gọi solve, khỏi lệ thuộc nghiệm hoà."""
    fx = FIXTURE[name]
    inst = table_inst(name)
    P = build_problem(inst)
    s_of = {it["id"]: it["s"] for it in fx["items"]}
    levels = [s_of.get(x.dish.id, 0) - x.m for x in P.dishes]
    res = {"levels": levels, "value": fx["optimal_value"], "forced_value": P.forced_value}
    levels_abs = {x.dish.id: x.m + t for x, t in zip(P.dishes, levels, strict=True)}
    return inst, P, res, levels_abs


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


# ---- vô nghiệm ----


def test_infeasible_messages():
    # bàn 10, ngân sách 300.000 < tiền nồi 356.000
    inst = table_inst("ban_10_nguoi", budget=300_000)
    P = build_problem(inst)
    assert P.infeasible and P.cap_money0 < 0
    assert order.infeasible_message(P) == "Ngân sách chưa đủ tiền nồi"
    # bàn 4, ghim bo1 ở 20 nửa phần (10 phần) vượt sức ăn
    inst = table_inst("ban_4_nguoi", pins={"bo1": 20})
    P = build_problem(inst)
    assert P.infeasible and P.cap_money0 == 1_012_000
    assert order.infeasible_message(P) == "Các món đã ghim đã vượt ngân sách hoặc sức ăn"


def test_solve_cached_skips_solve_when_infeasible():
    inst = table_inst("ban_4_nguoi", pins={"bo1": 20})
    P, res = order.solve_cached("khoa-thu", "abc", inst)
    assert P.infeasible and res is None


# ---- ba số lớn và chứng nhận ----


@pytest.mark.parametrize(
    ("name", "score", "cost", "grams", "per_head", "portions"),
    [
        ("ban_10_nguoi", "1.089", 2_988_000, 4650, "298.800 đ", "26,5"),
        ("ban_4_nguoi", "295", 1_193_000, 1800, "298.250 đ", "11"),
    ],
)
def test_totals(name, score, cost, grams, per_head, portions):
    inst, P, res, levels_abs = fixture_case(name)
    t = order.order_totals(inst, P, res, levels_abs)
    assert t["score"] == pytest.approx(FIXTURE[name]["optimal_value"], abs=1e-6)
    assert t["cost"] == cost == FIXTURE[name]["total_cost_incl_pot"]
    assert t["grams"] == pytest.approx(grams)
    assert t["portions"] == pytest.approx(FIXTURE[name]["total_portions"])
    texts = order.totals_texts(t)
    assert texts == {"score": score, "per_head": per_head, "portions": portions}


def test_totals_add_forced_value():
    # điểm hiển thị = value + forced_value (chốt 31, 46)
    inst, P, res, levels_abs = fixture_case("ban_4_nguoi")
    res = {**res, "value": 265.0, "forced_value": 30.0}
    assert order.order_totals(inst, P, res, levels_abs)["score"] == 295.0


def test_bars_ban10_both_red():
    inst, P, res, levels_abs = fixture_case("ban_10_nguoi")
    t = order.order_totals(inst, P, res, levels_abs)
    assert order.bar_pct(t["cost"], inst.budget) == pytest.approx(99.6)
    assert order.bar_pct(t["grams"], sum(inst.appetites_g)) == pytest.approx(100)
    html = order.bars_html(inst, t)
    assert html.count(order.BAR_FULL_COLOR) == 2 and order.BAR_COLOR not in html
    assert "Tiền (gồm nồi)" in html and "2.988.000 đ / 3.000.000 đ" in html
    assert "Sức ăn" in html and "4.650 g / 4.650 g" in html


def test_bars_not_red_below_97():
    # nghiệm ABC của bản JS cho bàn 10: 2.726.000 / 3.000.000 = 90,87%
    pct = order.bar_pct(2_726_000, 3_000_000)
    assert pct == pytest.approx(90.8667, abs=1e-3) and pct < order.FULL_PCT
    assert order.BAR_COLOR in order.bar_html("Tiền", "a", "b", pct)
    assert order.BAR_FULL_COLOR in order.bar_html("Tiền", "a", "b", 97.0)  # ngưỡng: >= 97 là đỏ
    assert order.BAR_FULL_COLOR not in order.bar_html("Tiền", "a", "b", 96.99)


def test_bar_pct_edges():
    assert order.bar_pct(0, 0) == 100.0  # cap == 0 coi là đầy
    assert order.bar_pct(10, -5) == 100.0
    assert order.bar_pct(500, 400) == 100.0  # chặn trên
    assert order.bar_pct(0, 400) == 0.0


# ---- bảng món ----

ROWS_BAN10 = "bo1 bo3 bo2 he1 hs2 hs3 hs6 vd1 vd2 vd3 rn4 rn5 tb2 tb3 tb1 ml1 ml4".split()


def test_rows_order_ban10():
    inst, P, res, levels_abs = fixture_case("ban_10_nguoi")
    rows = order.sorted_rows(P, levels_abs)
    assert [x.dish.id for x, _ in rows] == ROWS_BAN10
    assert all(s > 0 for _, s in rows)
    # s giảm dần trong nhóm: ba chỉ bò (s = 6) trước bò viên (2) trước bò cuộn (1); tb3 (2) trước tb1 (1)
    s_of = {x.dish.id: s for x, s in rows}
    assert s_of["bo3"] > s_of["bo2"] and s_of["tb3"] > s_of["tb1"]


def test_row_texts():
    inst, P, res, levels_abs = fixture_case("ban_10_nguoi")
    by_id = {x.dish.id: (x, s) for x, s in order.sorted_rows(P, levels_abs)}

    def texts(dish_id):
        x, s = by_id[dish_id]
        return order.row_texts(x, s, inst.r)

    bo1 = texts("bo1")
    assert bo1["sub"] == "3 phần · 600 g" and bo1["qty"] == "3"
    assert bo1["cost"] == "507.000 đ" and bo1["score"] == "196"
    bo2 = texts("bo2")
    assert bo2["sub"] == "1 nửa phần · 90 g" and bo2["qty"] == "0,5"
    assert bo2["cost"] == "120.000 đ" and bo2["score"] == "15"
    assert texts("tb2")["sub"] == "3 phần · 300 g"  # món không có nửa phần: s phần
    # fixture có hs2 s = 6; ví dụ docs/07 mục 4 là s = 5, nên gọi thẳng hàm với s = 5
    hs2 = order.row_texts(by_id["hs2"][0], 5, inst.r)
    assert hs2["sub"] == "2 phần + 1 nửa phần · 450 g" and hs2["qty"] == "2,5"
    assert texts("hs2")["sub"] == "3 phần · 540 g"


def test_pot_row_texts():
    broths = state.get_broths()
    row = order.pot_row_texts(4, ["mala", "cachua", "nam", "xuong"], broths, 356_000)
    assert row["title"] == "Nồi 4 ngăn" and row["cost"] == "356.000 đ"
    assert row["sub"] == "Mala cay, Cà chua, Nấm, Xương hầm"
    # chỉ lấy pot_size vị đầu
    assert order.pot_row_texts(2, ["nam", "mala", "xuong"], broths, 188_000)["sub"] == "Nấm, Mala cay"


def test_pin_label():
    for m, label in [(2, "ghim ≥ 1 phần"), (1, "ghim ≥ 0,5 phần")]:
        P = build_problem(table_inst("ban_10_nguoi", pins={"bo2": m}))
        x = next(x for x in P.dishes if x.dish.id == "bo2")
        assert x.m == m and order.pin_label(x) == label
    other = next(x for x in P.dishes if x.dish.id == "bo1")
    assert order.pin_label(other) is None


# ---- chip ai được ăn món mình thích ----


def counts_text(name: str) -> str:
    ss = table_ss(name)
    _, _, _, levels_abs = fixture_case(name)
    return ", ".join(f"{n} {g}/{t}" for n, g, t in order.happy_counts(ss["members"], ss["votes"], levels_abs))


def test_happy_ban10():
    assert counts_text("ban_10_nguoi") == (
        "An 6/7, Bình 4/8, Chi 4/8, Dũng 5/9, Giang 7/7, Hà 2/7, Khoa 5/8, Linh 5/7, Minh 5/7, Nam 5/8"
    )


def test_happy_ban4():
    assert counts_text("ban_4_nguoi") == "An 6/8, Bình 5/11, Chi 3/9, Dũng 4/11"


def test_happy_zero_and_chip_style():
    members = [{"name": "An"}, {"name": "Bình"}, {"name": "Chi"}]
    votes = {"An": {"bo1": 2, "bo2": 1}, "Bình": {"bo2": 1}}  # Chi không thích món nào
    levels_abs = {"bo1": 2, "bo2": 0}
    assert order.happy_counts(members, votes, levels_abs) == [("An", 1, 2), ("Bình", 0, 1), ("Chi", 0, 0)]
    # món bị bỏ (levels_abs không có) vẫn nằm trong mẫu số
    assert order.happy_counts(members, votes, {"bo1": 2}) == [("An", 1, 2), ("Bình", 0, 1), ("Chi", 0, 0)]
    counts = order.happy_counts(members, votes, levels_abs)
    ok, sad0, sad00 = (order.chip_html(i, n, g, t) for i, (n, g, t) in enumerate(counts))
    assert "1/2" in ok and "rgba(200,36,58" not in ok
    assert "0/1" in sad0 and "rgba(200,36,58" in sad0
    assert "0/0" in sad00 and "rgba(200,36,58" in sad00
    assert ">B</span>" in sad0  # vòng chữ cái đầu


def test_chip_escapes_name():
    assert "<script>" not in order.chip_html(0, "<script>x", 1, 1)


def test_cert_texts():
    kind, text = order.cert_message({"status": "proved"})
    assert kind == "success"
    assert text.replace("**", "") == (
        "Đã chứng minh: đây là đơn gọi được tổng điểm cao nhất với ngân sách và sức ăn này."
    )
    root = {"status": "bound_root", "ratio": 1074.6 / 1092.3}
    kind, text = order.cert_message(root)
    assert kind == "warning" and "đạt ít nhất 98,4%" in text and "cận trên lạc quan" in text
    bound = {"status": "bound", "ratio": (1058.8 + 30) / (1070.0 + 30)}
    kind, text = order.cert_message(bound)
    assert kind == "warning" and "Đạt ít nhất 99,0%" in text and "A\\* chưa duyệt hết cây" in text
    limit = {"status": "astar_limit", "ratio": None, "astar": {"nodes_generated": 250_000}}
    kind, text = order.cert_message(limit)
    assert kind == "error" and "sau 250.000 nút sinh ra" in text and "chế độ Tự động" in text
    kind, text = order.cert_message({"status": "infeasible"})
    assert kind == "error" and "Không tìm được đơn gọi hợp lệ" in text


# ---- chạy cả app (solve thật) ----


def run_app() -> AppTest:
    at = AppTest.from_file(APP).run(timeout=60)
    assert not at.exception
    return at


KHOI5 = ("Tổng điểm", "Mỗi người trả", "Tổng số phần")


def metrics(at: AppTest) -> list[str]:
    # chỉ ba ô của khối 5; khối 7 cũng có st.metric (leader cho sửa ở PR #67)
    return [m.value for m in at.metric if m.label in KHOI5]


def test_app_ban10_end_to_end():
    at = run_app()
    assert metrics(at) == ["1.089", "298.800 đ", "26,5"]
    assert any("Đã chứng minh" in s.value for s in at.success)
    lr = at.session_state["last_result"]
    assert set(lr) == {"inst", "P", "res", "levels_abs"}
    assert lr["res"]["status"] == "proved" and lr["res"]["value"] + lr["res"]["forced_value"] == 1089
    assert any(e.label == "Được thích nhưng chưa gọi" for e in at.expander)  # expander đóng sẵn (#60)


def test_app_keep_pin_then_unpin():
    at = run_app()
    at.button(key="order_keep_bo2").click().run(timeout=60)
    assert not at.exception
    assert at.session_state["pins"] == {"bo2": 1}  # mức tuyệt đối: 1 nửa phần
    assert metrics(at)[0] == "1.089"  # ghim s = 1 vẫn tối ưu (bản JS đo cùng giá trị)
    assert any("ghim ≥ 0,5 phần" in m.value for m in at.markdown)
    assert [b.label for b in at.button if b.key == "order_unpin_bo2"] == ["Bỏ ghim"]
    assert not [b for b in at.button if b.key == "order_keep_bo2"]
    at.button(key="order_unpin_bo2").click().run(timeout=60)
    assert at.session_state["pins"] == {}


def test_app_ban_dish():
    at = run_app()
    at.button(key="order_ban_bo1").click().run(timeout=60)
    assert not at.exception
    assert at.session_state["bans"] == {"bo1"}
    assert metrics(at)[0] == "978"  # giá trị tối ưu khi bỏ ba chỉ bò Mỹ
    assert not [b for b in at.button if b.key == "order_ban_bo1"]


def test_app_ban_removes_pin():
    at = run_app()
    at.button(key="order_keep_bo2").click().run(timeout=60)
    at.button(key="order_ban_bo2").click().run(timeout=60)
    assert at.session_state["pins"] == {} and at.session_state["bans"] == {"bo2"}


def test_app_infeasible_budget():
    at = run_app()
    at.session_state["budget"] = 300_000
    at.run(timeout=60)
    assert not at.exception
    assert metrics(at) == ["–", "–", "–"]
    assert [e.value for e in at.error] == ["Ngân sách chưa đủ tiền nồi"]
    assert not [b for b in at.button if b.key and b.key.startswith("order_ban_")]  # bảng ẩn
    lr = at.session_state["last_result"]
    assert lr["inst"] is not None and lr["res"] is None  # chốt 65


def test_app_infeasible_pin_can_be_removed():
    at = run_app()
    at.session_state["pins"] = {"bo1": 40}
    at.run(timeout=60)
    assert [e.value for e in at.error] == ["Các món đã ghim đã vượt ngân sách hoặc sức ăn"]
    at.button(key="order_unpin_bo1").click().run(timeout=60)  # chốt 51
    assert not at.error and metrics(at)[0] == "1.089"


def test_app_abc_mode_gives_warning_line():
    at = run_app()
    at.session_state["mode"] = "abc"
    at.run(timeout=60)
    assert not at.exception
    # Seed cố định: ABC thường chưa chạm cận trên nên ra dòng vàng bound_root; nếu chạm thì là proved
    res = at.session_state["last_result"]["res"]
    assert res["mode"] == "abc" and res["status"] in ("bound_root", "proved")
    if res["status"] == "bound_root":
        assert any("đạt ít nhất" in w.value for w in at.warning)
    else:
        assert any("Đã chứng minh" in s.value for s in at.success)
