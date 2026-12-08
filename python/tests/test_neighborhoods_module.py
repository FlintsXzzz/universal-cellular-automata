"""The public uca_engine.neighborhoods surface re-exports core offset expansion."""

from uca_engine import neighborhoods
from uca_engine.core.grid import expand_offsets


def test_module_reexports_the_core_expander():
    assert neighborhoods.expand_offsets is expand_offsets
    assert neighborhoods.__all__ == ["expand_offsets"]


def test_moore_offsets_are_lexicographic_and_exclude_the_centre():
    offsets = neighborhoods.expand_offsets(2, "moore", 1)
    assert offsets == sorted(offsets)
    assert len(offsets) == 8
    assert (0, 0) not in offsets
    assert offsets[0] == (-1, -1)
