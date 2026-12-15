"""Lý do món chưa gọi và đường cong ngân sách. Đặc tả: docs/04 mục 5, docs/05 mục 4."""

from __future__ import annotations

from hotpot.data import Instance
from hotpot.model import Problem


def explain_unordered(inst: Instance, P: Problem, levels: list[int]) -> list[dict]:
    """Mỗi món được thích mà lượng 0, kể cả món bị bỏ.

    Trả list {id, name, V, reason, over_money, over_gram, banned} (docs/12 chốt 62).
    """
    raise NotImplementedError


def budget_curve(inst: Instance, mode: str = "auto", points: int = 15) -> list[dict]:
    """Tổng điểm theo khoảng 15 mức ngân sách: list {budget, value, status}, dùng solve(quick=True)."""
    raise NotImplementedError
