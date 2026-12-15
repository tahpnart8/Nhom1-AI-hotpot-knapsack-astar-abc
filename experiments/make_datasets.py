"""Sinh D1–D3 ra data/instances/. Đặc tả: docs/06-du-lieu.md mục 3.5, docs/12 chốt 18–23.

Chạy: python -m experiments.make_datasets          (240 bộ, chưa gồm D3 kiểu both)
      python -m experiments.make_datasets --both   (thêm 30 bộ D3 both, cần greedy)
"""

from __future__ import annotations

import argparse
import sys
from collections import Counter
from pathlib import Path

from experiments.generator import generate, instance_id
from hotpot.data import save_instance_json

OUT_DIR = Path("data") / "instances"
SEEDS_D1 = range(1, 6)
SEEDS = range(1, 11)


def _config(dataset: str, n: int, people: int, score: str, tight: str) -> dict:
    return {"dataset": dataset, "n": n, "people": people, "score": score, "tight": tight}


def dataset_configs(both: bool = False) -> list[tuple[dict, int]]:
    """Danh sách (config, seed) cố định của D1–D3; both=True thì chỉ lấy 30 bộ D3 kiểu both."""
    d3_tights = ["both"] if both else ["money", "gram"]
    items: list[tuple[dict, int]] = []
    if not both:
        # D1: n ∈ {10, 15, 20} × người ∈ {3, 5} × seed 1–5 = 30 bộ (docs/12 chốt 21)
        for n in (10, 15, 20):
            for people in (3, 5):
                for seed in SEEDS_D1:
                    items.append((_config("D1", n, people, "rand", "base"), seed))
        for n in (20, 40, 60, 80, 120):
            for people in (4, 10, 20):
                for seed in SEEDS:
                    items.append((_config("D2", n, people, "rand", "base"), seed))
    for score in ("rand", "weak", "strong"):
        for tight in d3_tights:
            for seed in SEEDS:
                items.append((_config("D3", 40, 10, score, tight), seed))
    return items


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Sinh bộ dữ liệu thực nghiệm D1–D3")
    parser.add_argument("--both", action="store_true", help="chỉ sinh 30 bộ D3 kiểu both (cần greedy, #23)")
    args = parser.parse_args(argv)
    # Console Windows mặc định cp1252 không in được tiếng Việt có dấu
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    counts: Counter[str] = Counter()
    for config, seed in dataset_configs(both=args.both):
        inst = generate(config, seed)
        save_instance_json(inst, str(OUT_DIR / f"{instance_id(config, seed)}.json"))
        counts[config["dataset"]] += 1
    for dataset in sorted(counts):
        print(f"{dataset}: {counts[dataset]} file")
    print(f"Tổng: {sum(counts.values())} file trong {OUT_DIR}")


if __name__ == "__main__":
    main()
