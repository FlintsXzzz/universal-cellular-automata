"""Typed data contract for the parity evidence pipeline.

One home for the shapes that cross the Runner seam: cases in, engine results
back, classified rows out. Keep this module dependency-free.
"""

from __future__ import annotations

from typing import Any, TypedDict


class ParityCase(TypedDict, total=False):
    id: str
    category: str
    note: str
    rule: str
    model_id: str
    model: dict[str, Any]
    shape: list[int]
    generations: int
    seed: int
    dtype: str
    update: str
    boundary: str
    initial: list[float]
    init: dict[str, Any] | None
    unsupported: str | None


class CaseResult(TypedDict, total=False):
    frames: list[list[float]]
    generation: int
    rngState: int
    draws: int
    error: str
    unsupported: str


class Divergence(TypedDict, total=False):
    kind: str
    generation: int
    index: int
    coord: list[int]
    a: float
    b: float
    diff: float
    max_abs_diff: float
    a_engine: str
    b_engine: str
    draws: int
    expected: int
    actual: int | None


class ParityRow(TypedDict, total=False):
    id: str
    rule: str
    dtype: str
    boundary: str
    update: str
    dimensions: int
    shape: list[int]
    tolerance: float
    errors: dict[str, str]
    divergences: dict[str, Divergence]
    draws: int
    status: str
    note: str
