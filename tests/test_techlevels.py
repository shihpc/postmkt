#!/usr/bin/env python3
# tests/test_techlevels.py —— 代跑 tests/test_techlevels.mjs（加權指數支撐壓力帶產物 src/build_techlevels.mjs，
# 2026-12-09，規格 docs/tech-levels.md §7）。需要 node；免網路、免 token。
from __future__ import annotations

import os
import shutil
import subprocess

import pytest

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")


def test_techlevels_build():
    node = shutil.which("node")
    if not node:
        pytest.fail("找不到 node：本測試需要 node 執行 src/build_techlevels.mjs")
    out = subprocess.run([node, os.path.join(ROOT, "tests", "test_techlevels.mjs")],
                         capture_output=True, text=True, timeout=120)
    assert out.returncode == 0, out.stdout + out.stderr
