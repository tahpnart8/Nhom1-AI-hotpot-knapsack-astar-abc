"""Chạy kịch bản KB1–KB7, ghi nối tiếp results/results.csv, chạy tiếp được khi dừng giữa chừng.

Đặc tả: docs/08-thuc-nghiem-chuong4.md mục 5, 6, 9; docs/12 chốt 82–88.
Chạy: python -m experiments.run --scenario KB1 --pilot
"""

from __future__ import annotations

import argparse
import csv
import dataclasses
import itertools
import os
import subprocess
import sys
import time
import tracemalloc
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

import numpy as np
import yaml

from hotpot.abc_colony import abc
from hotpot.astar import astar
from hotpot.data import Instance, load_instance_json
from hotpot.greedy import greedy
from hotpot.model import Problem, build_problem, check_feasible, qty
from hotpot.solver import solve, solve_greedy_auto

COLUMNS = [
    "scenario", "dataset", "instance_id", "n", "people", "score_type", "tightness", "r",
    "algorithm", "params", "run_seed",
    "value", "opt", "opt_proven", "gap_pct", "status", "feasible",
    "time_s", "mem_peak_mb",
    "nodes_expanded", "nodes_generated", "open_max", "upper_bound",
    "evals", "scouts",
    "util_money", "util_gram", "total_portions", "n_levels",  # hai cột sau theo docs/12 chốt 83
    "code_version", "timestamp",
]  # fmt: skip
KEY_COLUMNS = ("scenario", "instance_id", "algorithm", "params", "run_seed", "r")  # docs/12 chốt 82
LOCKED_ABC = {"SN": 20, "limit": 40, "MCN": 150}
LOCKED_R = 0.6
PARAM_ORDER = {"astar": ("bound", "time_limit", "node_limit"), "abc": ("SN", "limit", "MCN")}
GROUP_KEYS = ("dataset", "n", "people", "score", "tight")


@dataclass
class Job:
    scenario: str
    inst: Instance
    algorithm: str
    params: dict
    seed: int | None
    r: float
    r_suffix: bool  # kịch bản có danh sách r (KB6) thì thêm ";r=..." vào params
    mem: bool

    @property
    def params_str(self) -> str:
        if self.algorithm == "greedy":
            s = "-"
        elif self.algorithm == "auto":
            s = "mode=auto"
        elif self.algorithm == "greedy_auto":
            s = "mode=greedy_auto"
        else:
            s = ";".join(f"{k}={fmt(self.params[k])}" for k in PARAM_ORDER[self.algorithm])
        return f"{s};r={fmt(self.r)}" if self.r_suffix else s

    @property
    def key(self) -> tuple[str, ...]:
        run_seed = "" if self.seed is None else str(self.seed)
        return (self.scenario, self.inst.meta["id"], self.algorithm, self.params_str, run_seed, fmt(self.r))


def fmt(x) -> str:
    """Một cách viết số duy nhất cho params và khoá (60, 3000000, 1.5, 0.5); đổi cách viết là chạy lại từ đầu.

    Không dùng f"{x:g}" vì nó viết 3000000 thành 3e+06.
    """
    if isinstance(x, float) and x.is_integer():
        x = int(x)
    return repr(x) if isinstance(x, float) else str(x)


# ---- cấu hình và danh sách lần chạy ----


def load_config(path: str) -> dict:
    with open(path, encoding="utf-8") as f:
        cfg = yaml.safe_load(f)
    abc_cfg = cfg["defaults"]["abc"]
    if {k: abc_cfg[k] for k in LOCKED_ABC} != LOCKED_ABC or cfg["defaults"]["r"] != LOCKED_R:
        sys.exit("Tham số mặc định đã bị khoá (AGENTS.md mục 3.9)")
    return cfg


def matches(meta: dict, data: dict) -> bool:
    """Lọc theo khoá meta; `seed: [a, b]` là đoạn, khoá khác là danh sách giá trị."""
    for k, allowed in data.items():
        if k == "seed":
            if not allowed[0] <= meta["seed"] <= allowed[1]:
                return False
        elif meta[k] not in allowed:
            return False
    return True


def load_instances(folder: str) -> list[Instance]:
    insts = [load_instance_json(str(p)) for p in sorted(Path(folder).glob("*.json"))]
    return sorted(insts, key=lambda i: tuple(i.meta[k] for k in (*GROUP_KEYS, "seed")))


def pilot_subset(insts: list[Instance], per_group: int) -> list[Instance]:
    """Mỗi nhóm (dataset, n, người, kiểu điểm, độ chật) giữ `per_group` bộ seed nhỏ nhất."""
    out = []
    for _, group in itertools.groupby(insts, key=lambda i: tuple(i.meta[k] for k in GROUP_KEYS)):
        out += sorted(group, key=lambda i: i.meta["seed"])[:per_group]
    return out


def run_settings(cfg: dict, run: dict) -> list[dict]:
    """Tham số = defaults.<thuật toán>, ghi đè bởi khoá của run, rồi bởi từng tổ hợp của grid."""
    base = dict(cfg["defaults"].get(run["algorithm"], {}))
    base.update({k: v for k, v in run.items() if k not in ("algorithm", "grid")})
    grid = run.get("grid", {})
    out = []
    for combo in itertools.product(*grid.values()):
        p = dict(base)
        p.update(zip(grid, combo, strict=True))
        out.append(p)
    return out


def plan_jobs(cfg: dict, name: str, insts: list[Instance], pilot: bool) -> list[Job]:
    sc = cfg["scenarios"][name]
    chosen = [i for i in insts if matches(i.meta, sc["data"])]
    if pilot:
        chosen = pilot_subset(chosen, cfg["pilot"]["per_group"])
    lo, hi = cfg["pilot"]["seeds"] if pilot else cfg["defaults"]["abc"]["seeds"]
    rs = sc.get("r", [cfg["defaults"]["r"]])
    jobs, seen = [], set()
    for inst in chosen:
        for r in rs:
            for run in sc["runs"]:
                for p in run_settings(cfg, run):
                    seeds = range(lo, hi + 1) if run["algorithm"] == "abc" else [None]
                    for seed in seeds:
                        job = Job(name, inst, run["algorithm"], p, seed, r, "r" in sc, bool(sc.get("mem")))
                        if job.key not in seen:  # KB4: ô MCN = 150 trùng ô SN = 20, limit = 40
                            seen.add(job.key)
                            jobs.append(job)
    return jobs


def load_opt(path: str) -> dict[tuple[str, str], tuple[float, str]]:
    """(instance_id, r) -> (opt, opt_proven); file chưa có cột r thì coi là r = 0,6 (docs/12 chốt 81)."""
    out = {}
    with open(path, encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            r = fmt(float(row.get("r") or LOCKED_R))
            out[(row["instance_id"], r)] = (float(row["opt"]), row["opt_proven"])
    return out


def code_version() -> str:
    try:
        v = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True,
                           check=True).stdout.strip()
        dirty = subprocess.run(["git", "status", "--porcelain", "--", "hotpot", "experiments/configs",
                                ":(glob)experiments/*.py"], capture_output=True, text=True, check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        return "unknown"
    if dirty.strip():
        print("CẢNH BÁO: code hoặc cấu hình chưa commit, code_version có hậu tố -dirty", file=sys.stderr)
        return f"{v}-dirty"
    return v


# ---- results.csv: ghi nối tiếp và resume ----


def open_results(path: Path, version: str) -> set[tuple[str, ...]]:
    """Dựng tập khoá đã chạy; cắt dòng dở cuối file; ghi header nếu file mới."""
    if not path.exists() or path.stat().st_size == 0:
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="") as f:
            csv.writer(f, lineterminator="\n").writerow(COLUMNS)
        return set()
    data = path.read_bytes()
    if not data.endswith(b"\n"):
        path.write_bytes(data[: data.rfind(b"\n") + 1])
        print("Bỏ dòng dở cuối file")
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != COLUMNS:
            sys.exit(f"Header của {path} khác {len(COLUMNS)} cột hiện tại: không trộn schema")
        rows = list(reader)
    old = sum(row["code_version"] != version for row in rows)
    if old:
        print(f"CẢNH BÁO: {old} dòng có code_version khác bản hiện tại ({version})", file=sys.stderr)
    return {tuple(row[k] for k in KEY_COLUMNS) for row in rows}


# ---- một lần chạy ----


def call(job: Job, P: Problem, time_limit: float | None = None, node_limit: int | None = None) -> dict:
    p = job.params
    if job.algorithm == "astar":
        tl = p["time_limit"] if time_limit is None else time_limit
        nl = p["node_limit"] if node_limit is None else node_limit
        return astar(P, time_limit=tl, node_limit=nl, bound=p["bound"])
    if job.algorithm == "abc":
        return abc(P, SN=p["SN"], limit=p["limit"], MCN=p["MCN"], seed=job.seed)
    if job.algorithm == "greedy":
        return greedy(P)
    if job.algorithm == "greedy_auto":  # đối chứng KB7: mốc L từ tham lam, cùng giới hạn A* như auto
        return solve_greedy_auto(P)
    return solve(P, mode="auto")


def timed(job: Job, inst: Instance) -> tuple[Problem, dict, float]:
    """time_s tính cả build_problem (docs/08 mục 7)."""
    t0 = time.perf_counter()
    P = build_problem(inst)
    res = call(job, P)
    return P, res, time.perf_counter() - t0


def mem_peak(job: Job, inst: Instance, res: dict) -> float:
    """Lượt riêng dưới tracemalloc (chậm 6–10 lần nên không đo giờ cùng lượt, docs/12 chốt 87)."""
    tracemalloc.start()
    try:
        P = build_problem(inst)
        if job.algorithm == "astar":
            nl = res["nodes_generated"] if res["status"] == "limit" else None  # dừng đúng chỗ lượt đo giờ
            call(job, P, time_limit=float("inf"), node_limit=nl)
        else:
            call(job, P)
        return tracemalloc.get_traced_memory()[1] / 2**20
    finally:
        tracemalloc.stop()


def has_solution(algorithm: str, res: dict) -> bool:
    if algorithm == "astar":
        return res["status"] in ("optimal", "incumbent_optimal")
    return res["status"] != "infeasible"


def counters(algorithm: str, res: dict) -> dict:
    """Số nút, cận trên, evals của từng thuật toán; auto, greedy_auto lấy từ dict con astar và abc."""
    combo = algorithm in ("auto", "greedy_auto")
    a = (res.get("astar") or {}) if combo else res if algorithm == "astar" else {}
    b = (res.get("abc") or {}) if algorithm == "auto" else res if algorithm == "abc" else {}
    ub = res.get("U") if combo else res.get("upper_bound") if algorithm == "astar" else None
    return {
        "nodes_expanded": a.get("nodes_expanded"), "nodes_generated": a.get("nodes_generated"),
        "open_max": a.get("open_max"), "upper_bound": ub, "evals": b.get("evals"), "scouts": b.get("scouts"),
    }  # fmt: skip


def rounded(x, nd: int):
    return "" if x is None else round(x, nd)


def run_one(job: Job, opt_map: dict, version: str, history_dir: Path | None) -> dict:
    inst = job.inst if job.r == job.inst.r else dataclasses.replace(job.inst, r=job.r)  # không sửa inst.r
    P, res, time_s = timed(job, inst)  # A* xác định nên chạy 1 lần (docs/12 chốt 88)
    meta = inst.meta
    row = {c: "" for c in COLUMNS}
    row.update({
        "scenario": job.scenario, "dataset": meta["dataset"], "instance_id": meta["id"], "n": meta["n"],
        "people": meta["people"], "score_type": meta["score"], "tightness": meta["tight"], "r": fmt(job.r),
        "algorithm": job.algorithm, "params": job.params_str, "run_seed": job.key[4], "status": res["status"],
        "time_s": round(time_s, 6), "n_levels": sum(x.T + 1 for x in P.dishes),
        "code_version": version, "timestamp": datetime.now().isoformat(timespec="seconds"),
    })  # fmt: skip
    row.update({k: rounded(v, 6) if k == "upper_bound" else ("" if v is None else v)
                for k, v in counters(job.algorithm, res).items()})
    opt = opt_map.get((meta["id"], fmt(job.r)))
    if opt:
        row["opt"], row["opt_proven"] = round(opt[0], 6), opt[1]
    if has_solution(job.algorithm, res):
        levels = res["levels"]
        ok = check_feasible(inst, P, levels)
        value = res["value"]
        row["feasible"] = str(ok)
        if not ok:
            row["status"] = "INFEASIBLE"
            print(f"LỖI: nghiệm không hợp lệ {job.key}", file=sys.stderr)
        row["value"] = round(value, 6)
        if opt and opt[0] > 0:
            row["gap_pct"] = round((opt[0] - value) / opt[0] * 100, 6)  # giữ dấu để lộ lỗi
        if len(levels) == len(P.dishes):
            pairs = list(zip(P.dishes, levels, strict=True))
            row["util_money"] = round(sum(x.c[t] for x, t in pairs) / P.cap_money, 6) if P.cap_money else ""
            row["util_gram"] = round(sum(x.g[t] for x, t in pairs) / P.cap_gram, 6) if P.cap_gram else ""
            row["total_portions"] = sum(qty(x.dish, x.m + t) for x, t in pairs)
    if job.mem and (job.algorithm == "astar" or (job.algorithm == "abc" and job.seed == 1)):
        row["mem_peak_mb"] = round(mem_peak(job, inst, res), 3)
    if history_dir is not None and job.algorithm == "abc":
        history_dir.mkdir(parents=True, exist_ok=True)
        np.save(history_dir / f"{meta['id']}_s{job.seed}.npy", np.asarray(res["history"], dtype=np.float64))
    return row


def wants_history(cfg: dict, job: Job) -> bool:
    h = cfg.get("history") or {}
    default = all(job.params.get(k) == v for k, v in LOCKED_ABC.items())
    return job.scenario == h.get("scenario") and job.inst.meta["id"] in h.get("instances", []) and default


# ---- dòng lệnh ----


def parse_args(argv: list[str] | None) -> argparse.Namespace:
    ap = argparse.ArgumentParser(description="Chạy kịch bản thực nghiệm KB1–KB7")
    ap.add_argument("--scenario", required=True, help="KB1 … KB7 hoặc all")
    ap.add_argument("--pilot", action="store_true", help="2 bộ mỗi nhóm, ABC dùng pilot.seeds")
    ap.add_argument("--config", default="experiments/configs/scenarios.yaml")
    ap.add_argument("--out", default=None, help="mặc định results/results.csv, pilot là results/pilot.csv")
    ap.add_argument("--instances", default="data/instances")
    ap.add_argument("--opt", default="data/opt.csv")
    return ap.parse_args(argv)


def main(argv: list[str] | None = None) -> None:
    if hasattr(sys.stdout, "reconfigure"):  # console Windows mặc định cp1252
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    args = parse_args(argv)
    cfg = load_config(args.config)
    names = list(cfg["scenarios"]) if args.scenario == "all" else [args.scenario]
    if any(n not in cfg["scenarios"] for n in names):
        sys.exit(f"Không có kịch bản {args.scenario} trong {args.config}")
    out = Path(args.out or ("results/pilot.csv" if args.pilot else "results/results.csv"))
    history_dir = out.parent / ("history_pilot" if args.pilot else "history")

    insts = load_instances(args.instances)
    plans = {}
    for name in names:
        plans[name] = plan_jobs(cfg, name, insts, args.pilot)
        if not plans[name]:
            sys.exit(f"Không tìm thấy bộ dữ liệu cho {name}: chạy python -m experiments.make_datasets")
    opt_map = load_opt(args.opt) if Path(args.opt).exists() else {}
    missing = sorted({j.inst.meta["id"] for js in plans.values() for j in js
                      if j.r == j.inst.r and (j.inst.meta["id"], fmt(j.r)) not in opt_map})
    if missing:
        sys.exit(f"Thiếu OPT {len(missing)} bộ, ví dụ {missing[0]}: chạy python -m experiments.compute_opt")

    version = code_version()
    done = open_results(out, version)
    t0, written, bad = time.perf_counter(), 0, 0
    f = open(out, "a", encoding="utf-8", newline="")  # noqa: SIM115 (đóng ở finally, kể cả khi Ctrl+C)
    try:
        writer = csv.DictWriter(f, fieldnames=COLUMNS, lineterminator="\n")
        for name in names:
            todo = [j for j in plans[name] if j.key not in done]
            print(f"{name}: còn {len(todo)}/{len(plans[name])} lần chạy")
            for job in todo:
                row = run_one(job, opt_map, version, history_dir if wants_history(cfg, job) else None)
                writer.writerow(row)
                f.flush()
                os.fsync(f.fileno())
                done.add(job.key)
                written += 1
                bad += row["status"] == "INFEASIBLE"
    except KeyboardInterrupt:
        print("Đã dừng. Chạy lại đúng lệnh này để tiếp tục.")
    finally:
        f.close()
    print(f"Ghi {written} dòng mới vào {out} trong {time.perf_counter() - t0:.1f} s")
    if bad:
        sys.exit(2)


if __name__ == "__main__":
    main()
