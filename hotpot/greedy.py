"""Hàm repair dùng chung cho ABC và tham lam đối chứng. Đặc tả: docs/03 mục 2, docs/04 mục 3."""

from __future__ import annotations

from hotpot.model import Problem


def repair(P: Problem, levels: list[int]) -> list[int]:
    """Bớt bước kém đáng giá nhất khi vượt, rồi thêm bước đáng giá nhất còn vừa."""
    raise NotImplementedError


def greedy(P: Problem) -> dict:
    """Tham lam đối chứng = repair([0] * D). Trả dict: levels, value, status, time_s."""
    raise NotImplementedError
