"""Visualization: rendering modes, palette determinism and file export."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest

from uca_engine import Simulation
from uca_engine.visualization import (
    render_frame,
    save_frames_png,
    save_gif,
    save_png,
    state_palette,
)
from uca_engine.visualization.colormap import viridis


def _grid() -> np.ndarray:
    g = np.zeros((6, 8), dtype=np.int32)
    g[1:3, 2:5] = 1
    return g


def test_render_state_mode_returns_uint8_hxwx3():
    frame = render_frame(_grid(), 2, mode="state")
    assert frame.dtype == np.uint8
    assert frame.shape == (6, 8, 3)


def test_render_heatmap_and_density_modes_have_expected_dtype_and_shape():
    g = _grid()
    heatmap = render_frame(g, 2, mode="heatmap")
    density = render_frame(g, 2, mode="density")
    for frame in (heatmap, density):
        assert frame.dtype == np.uint8
        assert frame.shape == (6, 8, 3)


def test_render_unknown_mode_raises():
    with pytest.raises(ValueError):
        render_frame(_grid(), 2, mode="bogus")


def test_palette_is_deterministic_and_distinct():
    a = state_palette(5)
    b = state_palette(5)
    assert np.array_equal(a, b)
    assert a.shape == (5, 3)
    assert len({tuple(row) for row in a.tolist()}) == 5


def test_viridis_lut_shape_and_range():
    lut = viridis(64)
    assert lut.shape == (64, 3)
    assert float(lut.min()) >= 0.0
    assert float(lut.max()) <= 1.0


def test_save_png_writes_non_trivial_file(tmp_path):
    p = tmp_path / "frame.png"
    save_png(p, _grid(), 2)
    assert p.exists()
    assert p.stat().st_size > 1024


def test_save_gif_writes_nonempty_file(tmp_path):
    sim = Simulation("game_of_life", shape=(16, 16), seed=2, initialize=False)
    p = tmp_path / "frame.gif"
    save_gif(p, sim, steps=5, fps=10)
    assert p.exists()
    assert p.stat().st_size > 1024


def test_save_frames_png_writes_requested_frames_and_creates_dir(tmp_path):
    sim = Simulation("game_of_life", shape=(16, 16), seed=2, initialize=True)
    out_dir = tmp_path / "nested" / "frames"
    saved = save_frames_png(out_dir, sim, steps=3)

    assert [Path(p).name for p in saved] == [
        "frame_0000.png",
        "frame_0001.png",
        "frame_0002.png",
    ]
    for p in saved:
        written = Path(p)
        assert written.exists()
        assert written.stat().st_size > 1024
        assert written.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"


def test_save_frames_png_single_step_writes_one_frame(tmp_path):
    sim = Simulation("game_of_life", shape=(16, 16), seed=2, initialize=False)
    saved = save_frames_png(tmp_path / "frames", sim, steps=1)
    assert len(saved) == 1
    assert (tmp_path / "frames" / "frame_0000.png").exists()
