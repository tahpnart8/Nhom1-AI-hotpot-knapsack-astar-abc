"""Artificial Bee Colony số nguyên. Đặc tả: docs/03-thuat-toan-abc.md.

Không đổi tên file thành abc.py: tên đó che module chuẩn abc của Python.
"""

from __future__ import annotations

import math
import random
import time

from hotpot.greedy import repair
from hotpot.model import EPS, Problem


def abc(P: Problem, SN: int = 20, limit: int = 40, MCN: int = 150, seed: int = 1) -> dict:
    """Trả dict: levels, value, status, time_s, evals, scouts, history (dài MCN + 1)."""
    t0 = time.perf_counter()
    if SN < 2:
        # bước lân cận cần một nguồn bạn k khác i (JS đọc S[1] không tồn tại khi SN = 1)
        raise ValueError("SN phải ≥ 2 (cần ít nhất một nguồn bạn để so)")
    if P.infeasible:
        return {"levels": [], "value": 0.0, "status": "infeasible", "time_s": time.perf_counter() - t0,
                "evals": 0, "scouts": 0, "history": []}
    X = P.dishes
    D = len(X)
    if D == 0:
        # không món nào: giữ bất biến len(history) == MCN + 1 (docs/12 chốt 57)
        return {"levels": [], "value": 0.0, "status": "feasible", "time_s": time.perf_counter() - t0,
                "evals": 0, "scouts": 0, "history": [0.0] * (MCN + 1)}

    rng = random.Random(seed)  # RNG riêng của lần chạy, không đụng RNG toàn cục
    rand = rng.random
    T = [x.T for x in X]
    V = [x.v for x in X]
    evals = 0
    scouts = 0

    def fitness(s: list[int]) -> float:
        """Tổng điểm của nguồn; mỗi lần gọi là một lần đánh giá."""
        nonlocal evals
        evals += 1
        return sum(v[t] for v, t in zip(V, s, strict=True))

    def new_source() -> list[int]:
        """Nguồn ngẫu nhiên thiên về lượng nhỏ (tích hai số đều trên [0, 1)), rồi sửa cho hợp lệ."""
        s = [int(rand() * rand() * (Tj + 1)) for Tj in T]
        return repair(P, s)

    # khởi tạo: sinh nguồn i xong mới sinh nguồn i + 1, đúng thứ tự gọi rng của bản JS
    S = [new_source() for _ in range(SN)]
    F = [fitness(s) for s in S]
    trial = [0] * SN
    b = max(range(SN), key=F.__getitem__)  # chỉ số đầu tiên đạt max, như indexOf
    best, best_value = S[b][:], F[b]
    history = [best_value]

    def step(i: int) -> None:
        """Bước lân cận (2.2) quanh nguồn i rồi chọn tham lam; dùng chung cho ong thợ và ong quan sát."""
        k = int(rand() * (SN - 1))
        if k >= i:
            k += 1  # nguồn bạn k khác i
        j = int(rand() * D)
        phi = rand() * 2 - 1
        y = S[i][:]
        # công thức (2.2), làm tròn nửa lên như Math.round của JS (round() của Python làm tròn về số chẵn)
        nv = math.floor(y[j] + phi * (y[j] - S[k][j]) + 0.5)
        if nv == y[j]:
            nv += 1 if rand() < 0.5 else -1  # bảo đảm nguồn mới khác nguồn cũ
        y[j] = min(T[j], max(0, nv))  # kẹp vào [0, T_j]
        y = repair(P, y)  # repair trả bản sao mới (docs/12 chốt 17)
        fy = fitness(y)
        if fy > F[i] + EPS:
            S[i], F[i], trial[i] = y, fy, 0
        else:
            trial[i] += 1

    for _ in range(MCN):
        for i in range(SN):  # pha ong thợ
            step(i)

        # pha ong quan sát: xác suất tính MỘT lần trước pha, rồi đi vòng tròn tới khi đủ SN lượt
        mx = max(max(F), 1e-12)
        p = [0.1 + 0.9 * f / mx for f in F]
        i = t = 0
        while t < SN:
            if rand() < p[i]:
                t += 1
                step(i)
            i = (i + 1) % SN

        for q in range(SN):  # ghi nhớ nguồn tốt nhất, so chặt không dung sai như JS
            if F[q] > best_value:
                best_value, best = F[q], S[q][:]

        # pha ong trinh sát, sau khi đã ghi nhớ best: chỉ nguồn có trial lớn nhất, khi vượt hẳn limit
        s = max(range(SN), key=trial.__getitem__)
        if trial[s] > limit:
            S[s] = new_source()
            F[s] = fitness(S[s])
            trial[s] = 0
            scouts += 1
        history.append(best_value)

    return {"levels": best, "value": float(best_value), "status": "feasible",
            "time_s": time.perf_counter() - t0, "evals": evals, "scouts": scouts, "history": history}
