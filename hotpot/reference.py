"""Solver chuẩn PuLP/CBC, chỉ làm thước đo OPT. Đặc tả: docs/04-solver-auto-reference.md mục 2."""

from __future__ import annotations

from hotpot.model import Problem


def solve_reference(P: Problem, time_limit: float = 120) -> dict:
    """Trả dict: levels, value, status ("Optimal" hoặc khác)."""
    raise NotImplementedError
