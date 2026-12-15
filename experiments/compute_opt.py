"""Tính OPT bằng PuLP cho D1–D3, ghi data/opt.csv. Đặc tả: docs/06-du-lieu.md mục 4, docs/12 chốt 68, 80, 81.

Chạy: python -m experiments.compute_opt
"""

from __future__ import annotations

import argparse
import csv
import dataclasses
import os
import sys
import time
from collections import Counter
from pathlib import Path

from hotpot.astar import astar
from hotpot.data import Instance, load_instance_json
from hotpot.model import build_problem, check_feasible
from hotpot.reference import solve_reference

COLUMNS = ["instance_id", "r", "opt", "opt_proven", "solver", "solver_time_s", "n_vars"]  # chốt 81 thêm r
EXTRA_R = {"D3": [0.5, 0.7, 0.8]}  # KB6 đổi r trên D3 nên cần OPT riêng (docs/12 chốt 81)


def solve_one(inst: Instance, time_limit: float) -> tuple[dict, list[str]]:
    """Một dòng của opt.csv cho một bộ ở r = inst.r, kèm danh sách lỗi (rỗng nếu ổn)."""
    P = build_problem(inst)
    row = {"instance_id": inst.meta["id"], "r": f"{inst.r!r}", "n_vars": sum(x.T + 1 for x in P.dishes)}
    if P.infeasible:  # dữ liệu sinh luôn có ngân sách > tiền nồi nên không gặp
        print(f"CẢNH BÁO: {row['instance_id']} vô nghiệm", file=sys.stderr)
        row.update(opt=repr(0.0), opt_proven="True", solver="infeasible", solver_time_s="0.000")
        return row, []
    t0 = time.perf_counter()
    ref = solve_reference(P, time_limit=time_limit)
    solver_time_s = time.perf_counter() - t0  # chỉ quanh solve_reference
    levels = ref["levels"]
    # tính lại từ mảng v, không lấy objective của CBC (sai số dấu phẩy động làm gap A* thành -1e-7 %)
    opt = sum(x.v[t] for x, t in zip(P.dishes, levels, strict=True))
    errors = []
    if abs(opt - ref["value"]) > 1e-6 * max(1.0, abs(opt)):
        errors.append(f"OPT tính lại {opt} khác objective của CBC {ref['value']}")
    if not check_feasible(inst, P, levels):
        errors.append("nghiệm PuLP không qua check_feasible")
    row.update(opt=repr(round(opt, 6)), opt_proven=str(bool(ref["proven"])), solver="pulp_cbc",
               solver_time_s=f"{solver_time_s:.3f}")  # fmt: skip
    return row, errors


def cross_check(inst: Instance, opt: float) -> tuple[bool, str]:
    """Kiểm chéo A* với PuLP (docs/02 mục 6): A* phải tối ưu, trùng OPT và qua check_feasible."""
    P = build_problem(inst)
    t0 = time.perf_counter()
    res = astar(P, time_limit=60, node_limit=3_000_000, bound="min")
    t = time.perf_counter() - t0
    ok = res["status"] == "optimal" and abs(res["value"] - opt) <= 1e-6
    ok = ok and check_feasible(inst, P, res["levels"])
    line = (f"{inst.meta['id']}: OPT {opt:g}, A* {res['value']:g} ({res['status']}, "
            f"{res['nodes_generated']} nút, {t:.2f} s){'' if ok else '  <-- LỆCH'}")  # fmt: skip
    return ok, line


def write_csv(rows: list[dict], out: Path) -> None:
    """Ghi file tạm cùng thư mục rồi os.replace: bị dừng giữa chừng không để lại file dở."""
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_name(out.name + ".tmp")
    with open(tmp, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(sorted(rows, key=lambda r: (r["instance_id"], float(r["r"]))))
    os.replace(tmp, out)


def main(argv: list[str] | None = None) -> None:
    if hasattr(sys.stdout, "reconfigure"):  # console Windows mặc định cp1252
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="Tính OPT bằng PuLP, ghi data/opt.csv")
    ap.add_argument("--instances", default="data/instances")
    ap.add_argument("--out", default="data/opt.csv")
    ap.add_argument("--time-limit", type=float, default=120)
    ap.add_argument("--check", choices=["D1", "all", "none"], default="D1", help="bộ nào kiểm chéo A*")
    args = ap.parse_args(argv)

    t_start = time.perf_counter()
    rows, broken, by_dataset = [], [], Counter()
    insts = []
    for path in sorted(Path(args.instances).glob("*.json")):
        inst = load_instance_json(str(path))
        inst.meta.setdefault("id", path.stem)
        if inst.meta["id"] != path.stem:
            print(f"CẢNH BÁO: {path.name} có meta.id = {inst.meta['id']}", file=sys.stderr)
        insts.append(inst)
        by_dataset[inst.meta.get("dataset", "khác")] += 1
        for r in [inst.r, *EXTRA_R.get(inst.meta.get("dataset"), [])]:
            row, errors = solve_one(inst if r == inst.r else dataclasses.replace(inst, r=r), args.time_limit)
            rows.append(row)
            if errors:
                broken.append(row["instance_id"])
                print(f"LỖI {row['instance_id']} r={row['r']}: {'; '.join(errors)}", file=sys.stderr)
    write_csv(rows, Path(args.out))

    mismatched = []
    if args.check != "none":
        opt_of = {(r["instance_id"], r["r"]): float(r["opt"]) for r in rows}
        chosen = [i for i in insts if args.check == "all" or i.meta.get("dataset") == "D1"]
        for inst in chosen:
            ok, line = cross_check(inst, opt_of[(inst.meta["id"], f"{inst.r!r}")])
            print(line)
            if not ok:
                mismatched.append(inst.meta["id"])
        print(f"Kiểm chéo A* với PuLP: {len(chosen) - len(mismatched)}/{len(chosen)} bộ trùng OPT")

    slowest = max(rows, key=lambda r: float(r["solver_time_s"]), default=None)
    print(", ".join(f"{k}: {v} bộ" for k, v in sorted(by_dataset.items())))
    print(f"{len(rows)} dòng trong {args.out}")
    print(f"opt_proven = False: {sum(r['opt_proven'] == 'False' for r in rows)} dòng")
    if slowest:
        print(f"PuLP lâu nhất: {slowest['solver_time_s']} s ({slowest['instance_id']}, r={slowest['r']})")
    print(f"Tổng thời gian: {time.perf_counter() - t_start:.1f} s")
    if mismatched or broken:  # docs/04 mục 2: lệch là có lỗi ở A* hoặc PuLP, phải tìm ra trước khi chạy
        print(f"Bộ lệch hoặc hỏng: {sorted(set(mismatched + broken))}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
