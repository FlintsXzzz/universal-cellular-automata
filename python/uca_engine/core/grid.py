"""Grid, neighborhood expansion and boundary handling (normative core).

Implements docs/SEMANTICS.md sections 1-3.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Iterable, Sequence

import numpy as np

MAX_CELLS = 1 << 24
MAX_STATES = 65536
MAX_OFFSETS = 4096


class SpecError(ValueError):
    """Structured validation error raised before any simulation state changes."""

    def __init__(self, code: str, message: str, path: str = "") -> None:
        super().__init__(f"{code}: {message}" + (f" (at {path})" if path else ""))
        self.code = code
        self.message = message
        self.path = path

    def as_dict(self) -> dict:
        return {"code": self.code, "message": self.message, "path": self.path}


def _lex_key(offset: tuple[int, ...]) -> tuple[int, ...]:
    """Lexicographic ascending, matching the TS comparator exactly."""
    return tuple(offset)


def _l1_ball_count(dimensions: int, radius: int) -> int:
    """Number of lattice points with ``sum(|x_i|) <= radius`` (including 0)."""
    ways = [0] * (radius + 1)
    ways[0] = 1
    for _ in range(dimensions):
        nxt = [0] * (radius + 1)
        for s, w in enumerate(ways):
            if not w:
                continue
            nxt[s] += w  # x = 0
            for k in range(1, radius - s + 1):
                nxt[s + k] += 2 * w  # x = +/- k
        ways = nxt
    return sum(ways)


def expand_offsets(
    dimensions: int,
    ntype: str,
    radius: int = 1,
    offsets: Sequence[Sequence[int]] | None = None,
) -> list[tuple[int, ...]]:
    """Expand a neighborhood definition into a sorted list of offsets.

    Order is normative: lexicographic ascending by the offset tuple.
    """
    if dimensions not in (1, 2, 3):
        raise SpecError(
            "bad_dimensions",
            f"dimensions must be 1, 2 or 3, got {dimensions}",
            "dimensions",
        )
    if ntype == "custom":
        if not offsets:
            raise SpecError(
                "bad_neighborhood",
                "custom neighborhood requires offsets",
                "neighborhood.offsets",
            )
        out: list[tuple[int, ...]] = []
        for o in offsets:
            try:
                components = tuple(o)
            except TypeError as exc:
                raise SpecError(
                    "bad_neighborhood",
                    f"offset {o!r} is not a sequence",
                    "neighborhood.offsets",
                ) from exc
            for v in components:
                if not isinstance(v, int) or isinstance(v, bool):
                    raise SpecError(
                        "bad_neighborhood",
                        f"offset component {v!r} must be an integer",
                        "neighborhood.offsets",
                    )
            o = components
            if len(o) != dimensions:
                raise SpecError(
                    "bad_neighborhood",
                    f"offset {list(o)} has {len(o)} components, expected {dimensions}",
                    "neighborhood.offsets",
                )
            if all(v == 0 for v in o):
                raise SpecError(
                    "bad_neighborhood",
                    "zero offset is not a neighbor",
                    "neighborhood.offsets",
                )
            out.append(o)
        uniq = sorted(set(out), key=_lex_key)
        if len(uniq) > MAX_OFFSETS:
            raise SpecError(
                "too_many_offsets",
                f"{len(uniq)} > {MAX_OFFSETS}",
                "neighborhood.offsets",
            )
        return uniq

    if ntype not in ("moore", "von_neumann"):
        raise SpecError(
            "bad_neighborhood",
            f"unknown neighborhood type {ntype!r}",
            "neighborhood.type",
        )
    if radius < 1:
        raise SpecError(
            "bad_neighborhood", "radius must be >= 1", "neighborhood.radius"
        )
    if radius > 64:
        raise SpecError(
            "too_many_offsets",
            f"radius {radius} exceeds the maximum 64",
            "neighborhood.radius",
        )
    # Count before enumerating: a large radius must fail fast, not allocate.
    predicted = (
        (2 * radius + 1) ** dimensions - 1
        if ntype == "moore"
        else _l1_ball_count(dimensions, radius) - 1
    )
    if predicted > MAX_OFFSETS:
        raise SpecError(
            "too_many_offsets",
            f"{predicted} > {MAX_OFFSETS}",
            "neighborhood",
        )

    ranges = [range(-radius, radius + 1)] * dimensions
    import itertools

    out = []
    for combo in itertools.product(*ranges):
        if ntype == "moore":
            inside = max(abs(v) for v in combo) <= radius
        else:
            inside = sum(abs(v) for v in combo) <= radius
        if inside and any(v != 0 for v in combo):
            out.append(combo)
    out.sort(key=_lex_key)
    if len(out) > MAX_OFFSETS:
        raise SpecError(
            "too_many_offsets", f"{len(out)} > {MAX_OFFSETS}", "neighborhood"
        )
    return out


_PAD_MODE = {
    "periodic": "wrap",
    "dead": "constant",
    "reflective": "symmetric",
    "clamp": "edge",
}


@dataclass(frozen=True)
class GridSpec:
    shape: tuple[int, ...]
    boundary: str
    background: float = 0
    offsets: tuple[tuple[int, ...], ...] = ()

    @property
    def cell_count(self) -> int:
        n = 1
        for s in self.shape:
            n *= s
        return n

    def pad_width(self) -> list[tuple[int, int]]:
        pads = []
        for axis, size in enumerate(self.shape):
            m = max((abs(o[axis]) for o in self.offsets), default=0)
            pads.append((m, m))
        return pads


def axis_preimages(size: int, pad: int, boundary: str) -> list[list[int]]:
    """Padded indices that alias each canonical index under ``boundary``.

    A padded grid contains ``pad`` extra cells on each side. Several padded
    positions can resolve to the same canonical cell (periodic wrap, reflective
    mirror, clamp edge); a cell-wise write must update every alias, otherwise a
    later cell in the same sweep reads a stale halo. The returned list maps a
    canonical index to its padded positions (including the canonical one).
    """
    if boundary not in _PAD_MODE:
        raise SpecError("bad_boundary", f"unknown boundary {boundary!r}", "boundary")
    out: list[list[int]] = [[] for _ in range(size)]
    for q in range(-pad, size + pad):
        if boundary == "periodic":
            r = q % size
        elif boundary == "reflective":
            qq = q
            while qq < 0 or qq >= size:
                qq = -qq - 1 if qq < 0 else 2 * size - qq - 1
            r = qq
        elif boundary == "clamp":
            r = 0 if q < 0 else (size - 1 if q >= size else q)
        else:  # dead: the halo is constant background, never written
            if q < 0 or q >= size:
                continue
            r = q
        out[r].append(q + pad)
    return out


def validate_shape(shape: Sequence[int], dimensions: int) -> tuple[int, ...]:
    if len(shape) != dimensions:
        raise SpecError(
            "bad_shape",
            f"shape {list(shape)} has {len(shape)} axes, model has {dimensions}",
            "shape",
        )
    for i, s in enumerate(shape):
        if not isinstance(s, int) or s < 1:
            raise SpecError(
                "bad_shape", f"axis {i} size {s} must be a positive integer", "shape"
            )
    cells = 1
    for s in shape:
        cells *= s
    if cells > MAX_CELLS:
        raise SpecError(
            "too_large", f"{cells} cells exceeds limit {MAX_CELLS}", "shape"
        )
    return tuple(shape)


def pad_grid(grid: np.ndarray, spec: GridSpec) -> np.ndarray:
    """Pad the grid so every offset slice is valid."""
    mode = _PAD_MODE.get(spec.boundary)
    if mode is None:
        raise SpecError(
            "bad_boundary", f"unknown boundary {spec.boundary!r}", "boundary"
        )
    pads = spec.pad_width()
    if all(p == (0, 0) for p in pads):
        return grid
    if mode == "constant":
        bg = spec.background
        if np.issubdtype(grid.dtype, np.integer):
            if not isinstance(bg, (int, float, np.integer, np.floating)):
                raise SpecError(
                    "bad_background", "background must be a number", "background"
                )
            bgf = float(bg)
            if not math.isfinite(bgf) or not bgf.is_integer():
                raise SpecError(
                    "bad_background",
                    "background must be an integer for integer grids",
                    "background",
                )
            bg = int(bgf)
        return np.pad(grid, pads, mode="constant", constant_values=bg)
    return np.pad(grid, pads, mode=mode)


def shifted_slices(
    padded: np.ndarray,
    offset: Sequence[int],
    pads: Sequence[tuple[int, int]],
    shape: Sequence[int],
):
    """Return the slice of ``padded`` corresponding to neighbor ``offset``."""
    idx = []
    for axis, o in enumerate(offset):
        start = pads[axis][0] + o
        idx.append(slice(start, start + shape[axis]))
    return padded[tuple(idx)]


def accumulate_counts(
    padded: np.ndarray, spec: GridSpec, mask_values: Iterable[int] | None = None
) -> np.ndarray:
    """Count, for every cell, how many neighbours have a state in ``mask_values``.

    ``mask_values=None`` sums neighbour values (used by binary life rules).
    """
    pads = spec.pad_width()
    shape = spec.shape
    # Never truncate the first view: float grids must keep their fractional
    # values when accumulating (the contract's accumulator is result_type).
    acc_dtype = np.result_type(padded.dtype, np.int32)
    acc = None
    if mask_values is None:
        for off in spec.offsets:
            view = shifted_slices(padded, off, pads, shape)
            acc = view.astype(acc_dtype, copy=True) if acc is None else acc + view
    else:
        vals = sorted(set(mask_values))
        acc_dtype = np.result_type(np.bool_, np.int32)
        # Build a boolean mask of "is one of vals" once, then sum views.
        if len(vals) == 1:
            target = vals[0]
            b = padded == target
            for off in spec.offsets:
                view = shifted_slices(b, off, pads, shape)
                acc = view.astype(acc_dtype, copy=True) if acc is None else acc + view
        else:
            b = np.isin(padded, vals)
            for off in spec.offsets:
                view = shifted_slices(b, off, pads, shape)
                acc = view.astype(acc_dtype, copy=True) if acc is None else acc + view
    if acc is None:
        return np.zeros(shape, dtype=acc_dtype)
    return acc


def neighbour_any(padded: np.ndarray, spec: GridSpec, target: int) -> np.ndarray:
    """Boolean array: does any neighbour equal ``target``?"""
    pads = spec.pad_width()
    b = padded == target
    out = np.zeros(spec.shape, dtype=bool)
    for off in spec.offsets:
        out |= shifted_slices(b, off, pads, spec.shape)
    return out


def neighbour_sum(padded: np.ndarray, spec: GridSpec) -> np.ndarray:
    return accumulate_counts(padded, spec, None)
