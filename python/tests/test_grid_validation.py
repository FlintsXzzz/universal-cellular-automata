"""Grid-level validation: expand_offsets/boundary/shape guards raise SpecError."""

from __future__ import annotations

from types import SimpleNamespace

import numpy as np
import pytest

from uca_engine.core.grid import (
    MAX_CELLS,
    MAX_OFFSETS,
    SpecError,
    accumulate_counts,
    axis_preimages,
    expand_offsets,
    pad_grid,
    validate_shape,
)


def _code(excinfo):
    return excinfo.value.code


def test_expand_offsets_rejects_bad_dimensions():
    with pytest.raises(SpecError) as ei:
        expand_offsets(4, "moore")
    assert _code(ei) == "bad_dimensions"


def test_expand_offsets_custom_requires_offsets():
    for offsets in (None, []):
        with pytest.raises(SpecError) as ei:
            expand_offsets(2, "custom", offsets=offsets)
        assert _code(ei) == "bad_neighborhood"


def test_expand_offsets_custom_rejects_non_sequence_offset():
    with pytest.raises(SpecError) as ei:
        expand_offsets(2, "custom", offsets=[5])
    assert _code(ei) == "bad_neighborhood"


@pytest.mark.parametrize("bad", [(1.5, 0), (True, 0), ("1", 0)])
def test_expand_offsets_custom_rejects_non_int_components(bad):
    with pytest.raises(SpecError) as ei:
        expand_offsets(2, "custom", offsets=[bad])
    assert _code(ei) == "bad_neighborhood"


def test_expand_offsets_custom_rejects_wrong_component_count():
    with pytest.raises(SpecError) as ei:
        expand_offsets(2, "custom", offsets=[(1,)])
    assert _code(ei) == "bad_neighborhood"


def test_expand_offsets_custom_rejects_too_many_offsets():
    offsets = [
        (x, y) for x in range(-70, 71) for y in range(-70, 71) if (x, y) != (0, 0)
    ][: MAX_OFFSETS + 1]
    with pytest.raises(SpecError) as ei:
        expand_offsets(2, "custom", offsets=offsets)
    assert _code(ei) == "too_many_offsets"


def test_expand_offsets_rejects_unknown_type_and_bad_radius():
    with pytest.raises(SpecError) as ei:
        expand_offsets(2, "hex")
    assert _code(ei) == "bad_neighborhood"

    with pytest.raises(SpecError) as ei:
        expand_offsets(2, "moore", radius=0)
    assert _code(ei) == "bad_neighborhood"

    with pytest.raises(SpecError) as ei:
        expand_offsets(2, "moore", radius=65)
    assert _code(ei) == "too_many_offsets"


def test_expand_offsets_rejects_predicted_too_many_before_enumerating():
    # Moore radius 33 in 2D predicts 67**2 - 1 = 4488 offsets > MAX_OFFSETS.
    with pytest.raises(SpecError) as ei:
        expand_offsets(2, "moore", radius=33)
    assert _code(ei) == "too_many_offsets"


def test_axis_preimages_rejects_unknown_boundary():
    with pytest.raises(SpecError) as ei:
        axis_preimages(4, 1, "diagonal")
    assert _code(ei) == "bad_boundary"


def test_validate_shape_rejects_nonpositive_axis():
    with pytest.raises(SpecError) as ei:
        validate_shape((4, 0), 2)
    assert _code(ei) == "bad_shape"


def test_validate_shape_accepts_exactly_max_cells():
    # Pure shape arithmetic: no grid is allocated at this boundary.
    side = int(MAX_CELLS**0.5)
    assert side * side == MAX_CELLS
    assert validate_shape((side, side), 2) == (side, side)


def test_validate_shape_rejects_one_cell_over_max():
    side = int(MAX_CELLS**0.5)
    with pytest.raises(SpecError) as ei:
        validate_shape((side, side + 1), 2)
    assert _code(ei) == "too_large"


def test_pad_grid_rejects_unknown_boundary():
    spec = SimpleNamespace(
        boundary="nope", pad_width=lambda: [(1, 1), (1, 1)], background=0
    )
    with pytest.raises(SpecError) as ei:
        pad_grid(np.zeros((2, 2), dtype=np.int32), spec)
    assert _code(ei) == "bad_boundary"


def test_pad_grid_zero_pads_returns_grid_unchanged():
    grid = np.zeros((2, 2), dtype=np.int32)
    spec = SimpleNamespace(
        boundary="periodic", pad_width=lambda: [(0, 0), (0, 0)], background=0
    )
    assert pad_grid(grid, spec) is grid


def test_pad_grid_rejects_non_numeric_background_for_integer_grid():
    spec = SimpleNamespace(
        boundary="dead", pad_width=lambda: [(1, 1), (1, 1)], background="zero"
    )
    with pytest.raises(SpecError) as ei:
        pad_grid(np.zeros((2, 2), dtype=np.int32), spec)
    assert _code(ei) == "bad_background"


def test_accumulate_counts_with_no_offsets_returns_zeros():
    spec = SimpleNamespace(pad_width=lambda: [(0, 0), (0, 0)], shape=(2, 3), offsets=[])
    out = accumulate_counts(np.ones((2, 3), dtype=np.int32), spec, None)
    assert out.shape == (2, 3)
    assert np.array_equal(out, np.zeros((2, 3), dtype=out.dtype))
