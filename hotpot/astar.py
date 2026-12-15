"""A* cho bài cái túi lẩu. Đặc tả: docs/02-thuat-toan-astar.md. Port hàm astar() của bản JS."""

from __future__ import annotations

from hotpot.model import Problem


def astar(
    P: Problem,
    time_limit: float = 60,
    node_limit: int = 3_000_000,  # đếm nút sinh ra (docs/02 mục 4)
    incumbent: float | None = None,
    bound: str = "min",  # "min" | "gram" | "money"
) -> dict:
    """Trả dict: levels, value, status, time_s, nodes_expanded, nodes_generated, open_max,
    upper_bound, root_ub (docs/02 mục 3)."""
    raise NotImplementedError


def root_upper_bound(P: Problem, bound: str = "min") -> float:
    """Chỉ tính cận gốc UB, không tìm kiếm (dùng cho chế độ abc của solver)."""
    raise NotImplementedError
