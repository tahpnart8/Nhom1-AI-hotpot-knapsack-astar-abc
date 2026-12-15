"""Artificial Bee Colony số nguyên. Đặc tả: docs/03-thuat-toan-abc.md.

Không đổi tên file thành abc.py: tên đó che module chuẩn abc của Python.
"""

from __future__ import annotations

from hotpot.model import Problem


def abc(P: Problem, SN: int = 20, limit: int = 40, MCN: int = 150, seed: int = 1) -> dict:
    """Trả dict: levels, value, status, time_s, evals, scouts, history (dài MCN + 1)."""
    raise NotImplementedError
