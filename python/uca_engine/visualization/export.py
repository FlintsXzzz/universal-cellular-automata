"""PNG and GIF export built on the matplotlib Agg backend."""

from __future__ import annotations

import copy
from pathlib import Path

import numpy as np

from ..core import Simulation, SpecError
from .render import render_frame

__all__ = ["save_png", "save_gif", "save_frames_png"]


def _plotting():
    """Import matplotlib on first use so the core engine needs no [viz] extra."""
    try:
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        from matplotlib.animation import FuncAnimation, PillowWriter
    except ImportError as exc:  # pragma: no cover - depends on the [viz] extra
        raise SpecError(
            "missing_viz",
            "rendering requires matplotlib; install the [viz] extra "
            "(e.g. pip install -e '.[viz]')",
            "matplotlib",
        ) from exc
    return plt, FuncAnimation, PillowWriter


def _capture_grids(simulation, steps: int) -> list:
    """Return up to ``steps`` grid snapshots starting from the current grid."""
    sim = copy.deepcopy(simulation)
    grids = [sim.grid.copy()]
    for _ in range(max(0, int(steps) - 1)):
        sim.step()
        grids.append(sim.grid.copy())
    return grids


def _figure(plt, frame):
    fig = plt.figure()
    ax = fig.add_axes([0.0, 0.0, 1.0, 1.0])
    ax.imshow(frame)
    ax.axis("off")
    return fig, ax


def save_png(path, grid, states, **kw) -> str:
    """Write a single RGB PNG frame for ``grid`` to ``path``."""
    plt, _, _ = _plotting()
    mode = kw.get("mode", "state")
    frame = render_frame(grid, states, mode=mode)
    fig, ax = _figure(plt, frame)
    fig.savefig(str(path), dpi=110, bbox_inches="tight")
    plt.close(fig)
    return str(path)


def save_gif(path, simulation, steps, fps: int = 10, **kw) -> str:
    """Write a GIF of ``steps`` frames from ``simulation`` to ``path``."""
    plt, FuncAnimation, PillowWriter = _plotting()
    mode = kw.get("mode", "state")
    grids = _capture_grids(simulation, steps)
    frames = [render_frame(g, simulation.states, mode=mode) for g in grids]
    fig, ax = _figure(plt, frames[0])
    ax.imshow(frames[0])
    ax.axis("off")
    anim = FuncAnimation(
        fig,
        lambda i: frames[min(int(i), len(frames) - 1)],
        frames=len(frames),
        interval=1000.0 / int(fps),
    )
    writer = PillowWriter(fps=int(fps))
    anim.save(str(path), writer=writer)
    plt.close(fig)
    return str(path)


def save_frames_png(dir, simulation, steps) -> list[str]:
    """Write ``steps`` rendered frames into the directory ``dir``."""
    out_dir = Path(dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    grids = _capture_grids(simulation, steps)
    saved: list[str] = []
    for i, g in enumerate(grids):
        p = out_dir / f"frame_{i:04d}.png"
        save_png(p, g, simulation.states)
        saved.append(str(p))
    return saved
