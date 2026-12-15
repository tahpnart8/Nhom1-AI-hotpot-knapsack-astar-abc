"""Ba chế độ giải của app: abc | astar | auto. Đặc tả: docs/04-solver-auto-reference.md mục 1."""

from __future__ import annotations

from hotpot.model import Problem


def solve(P: Problem, mode: str = "auto", quick: bool = False) -> dict:
    """status: proved | bound | bound_root | astar_limit, kèm U (docs/04 mục 1)."""
    raise NotImplementedError
