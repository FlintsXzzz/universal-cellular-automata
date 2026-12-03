"""Deterministic state and continuous colormaps for frame rendering."""

from __future__ import annotations

import numpy as np

__all__ = ["state_palette", "viridis"]


#: Golden-angle hue step: guarantees perceptually distinct hues for many states.
_HSL_HUE_STEP = 137.508

#: Saturation / lightness used by :func:`state_palette`.
_SATURATION = 0.85
_LIGHTNESS = 0.5

#: Viridis-like control colors as RGB triples in [0, 1] (dark purple -> yellow).
_VIRIDIS_COLORS = np.array(
    [
        [0.267004, 0.004874, 0.329415],
        [0.282623, 0.140926, 0.457517],
        [0.253935, 0.265254, 0.529983],
        [0.206756, 0.371758, 0.553117],
        [0.163625, 0.471133, 0.558148],
        [0.127568, 0.566949, 0.550556],
        [0.134696, 0.658636, 0.517649],
        [0.267005, 0.738298, 0.440759],
        [0.478633, 0.821706, 0.313538],
        [0.741388, 0.873449, 0.149561],
        [0.940015, 0.975158, 0.131579],
    ],
    dtype=np.float64,
)


def _hsl_to_rgb(h: float, s: float, l: float) -> tuple[float, float, float]:
    """Convert HSL (h in degrees, s/l in [0, 1]) to linear RGB in [0, 1]."""
    hue = (h % 360.0) / 60.0
    i = int(hue) % 6
    f = hue - int(hue)
    c = (1.0 - abs(2.0 * l - 1.0)) * s
    x = c * (1.0 - abs((f * 2.0) % 2.0 - 1.0))
    m = l - c / 2.0
    r, g, b = (
        (c, x, 0.0),
        (x, c, 0.0),
        (0.0, c, x),
        (0.0, x, c),
        (x, 0.0, c),
        (c, 0.0, x),
    )[i]
    return (r + m, g + m, b + m)


def state_palette(n_states: int) -> np.ndarray:
    """Deterministic perceptually distinct RGB palette for ``n_states``.

    Returns an array of shape ``(n_states, 3)`` with float values in ``[0, 1]``.
    Hue is derived from a fixed golden-angle wheel keyed on the state index,
    so the palette is fully deterministic and independent of the number of
    requested states.
    """
    n = max(int(n_states), 1)
    hues = (np.arange(n, dtype=np.float64) * _HSL_HUE_STEP) % 360.0
    out = np.zeros((n, 3), dtype=np.float64)
    for i, h in enumerate(hues):
        out[i] = _hsl_to_rgb(float(h), _SATURATION, _LIGHTNESS)
    return out


def _viridis_color(t: float) -> tuple[float, float, float]:
    """Linearly interpolate the viridis-like colors at position ``t`` in [0, 1]."""
    t = min(max(float(t), 0.0), 1.0)
    n = len(_VIRIDIS_COLORS)
    pos = t * (n - 1)
    i = int(min(pos, n - 2))
    f = pos - i
    r = _VIRIDIS_COLORS[i][0] + (_VIRIDIS_COLORS[i + 1][0] - _VIRIDIS_COLORS[i][0]) * f
    g = _VIRIDIS_COLORS[i][1] + (_VIRIDIS_COLORS[i + 1][1] - _VIRIDIS_COLORS[i][1]) * f
    b = _VIRIDIS_COLORS[i][2] + (_VIRIDIS_COLORS[i + 1][2] - _VIRIDIS_COLORS[i][2]) * f
    return (float(r), float(g), float(b))


def viridis(n: int = 256) -> np.ndarray:
    """Return an ``(n, 3)`` array of viridis-like RGB samples in ``[0, 1]``."""
    count = max(int(n), 2)
    ts = np.linspace(0.0, 1.0, count)
    return np.array([_viridis_color(float(t)) for t in ts], dtype=np.float64)
