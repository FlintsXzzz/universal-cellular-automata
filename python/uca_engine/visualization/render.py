"""Render grid states as RGB frame arrays for PNG and GIF export."""

from __future__ import annotations

import itertools

import numpy as np

from .colormap import state_palette, viridis

__all__ = ["render_frame"]


def _to_uint8(rgb: np.ndarray) -> np.ndarray:
    arr = np.clip(np.asarray(rgb, dtype=np.float64), 0.0, 1.0)
    return (arr * 255.0).round().astype(np.uint8)


def _box_filter(data: np.ndarray, radius: int) -> np.ndarray:
    """Mean over the (2*radius+1) box centred on each cell (zero padded)."""
    arr = np.asarray(data, dtype=np.float64)
    shape = arr.shape
    if radius < 1 or arr.size == 0:
        return arr.copy()
    window = 2 * int(radius) + 1
    padded = np.pad(arr, [(int(radius), int(radius))] * arr.ndim, mode="constant")
    acc = np.zeros(shape, dtype=np.float64)
    offsets = list(
        itertools.product(*[range(-int(radius), int(radius) + 1)] * arr.ndim)
    )
    for offs in offsets:
        starts = tuple(int(radius) + int(o) for o in offs)
        sl = tuple(slice(st, st + s) for st, s in zip(starts, shape))
        acc = acc + padded[sl]
    return acc / len(offsets)


def _heatmap(data: np.ndarray, lo: float, hi: float) -> np.ndarray:
    arr = np.asarray(data, dtype=np.float64)
    if hi <= lo:
        hi = lo + 1.0
    t = np.clip((arr - lo) / (hi - lo), 0.0, 1.0)
    lut = viridis(256)
    idx = np.clip((t * float(lut.shape[0] - 1)).astype(np.int64), 0, lut.shape[0] - 1)
    return _to_uint8(lut[idx])


def render_frame(
    grid,
    states,
    *,
    mode: str = "state",
    radius: int = 1,
    vmin: float | None = None,
    vmax: float | None = None,
) -> np.ndarray:
    """Render a grid into an RGB frame of shape ``HxWx3`` with dtype uint8.

    Parameters
    ----------
    grid:
        Grid array (int32 for discrete states, float32 for continuous).
    states:
        Number of discrete states (ignored for pure heatmap/density modes).
    mode:
        One of ``"state"``, ``"heatmap"`` or ``"density"``.
    radius:
        Box-filter radius used by the ``"density"`` mode.
    vmin / vmax:
        Value range for ``"heatmap"`` normalization (defaults: 0 and max).

    Returns
    -------
    numpy.ndarray
        ``uint8`` array of shape ``grid.shape + (3,)`` (``HxWx3`` in 2D).
    """
    data = np.asarray(grid)
    if mode == "state":
        n = max(int(states), 2)
        pal = state_palette(n)
        idx = np.clip(np.rint(data.astype(np.float64)), 0.0, float(n - 1)).astype(
            np.int64
        )
        return _to_uint8(pal[idx])
    if mode == "heatmap":
        hi = (
            float(vmax)
            if vmax is not None
            else float(np.max(data))
            if data.size
            else 0.0
        )
        lo = float(vmin) if vmin is not None else 0.0
        return _heatmap(data, lo, hi)
    if mode == "density":
        dens = _box_filter(data, int(radius))
        return _heatmap(dens, 0.0, 1.0)
    raise ValueError(f"unknown render mode {mode!r}")
