"""Kiểm tra khung repo: package import được và không che module chuẩn abc."""

import abc as std_abc
import importlib


def test_hotpot_modules_import():
    for name in ["data", "model", "astar", "abc_colony", "greedy", "solver", "reference", "whatif"]:
        importlib.import_module(f"hotpot.{name}")


def test_standard_abc_module_not_shadowed():
    assert hasattr(std_abc, "ABC")
