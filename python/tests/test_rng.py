import numpy as np
import pytest

from uca_engine.core.rng import Mulberry32


def test_snapshot_restore_known_answer_and_u32_wrap():
    rng = Mulberry32(42)
    for _ in range(3):
        rng.next_u32()

    snapshot = rng.get_state()
    expected = [rng.next_u32() for _ in range(4)]

    restored = Mulberry32(0)
    restored.set_state(snapshot)
    assert [restored.next_u32() for _ in range(4)] == expected

    restored.set_state(0xFFFFFFFF)
    assert restored.get_state() == 0xFFFFFFFF

    restored.set_state(-1)
    assert restored.get_state() == 0xFFFFFFFF

    restored.set_state(0x1_0000_0000 + 0x6D2B79F5)
    assert restored.get_state() == 0x6D2B79F5


def test_get_state_initial_seed_wraps():
    assert Mulberry32(0).get_state() == 0
    assert Mulberry32(0x6D2B79F5).get_state() == 0x6D2B79F5
    assert Mulberry32(0xFFFFFFFF).get_state() == 0xFFFFFFFF
    assert Mulberry32(-1).get_state() == 0xFFFFFFFF


def test_seed_must_be_int():
    with pytest.raises(TypeError):
        Mulberry32("42")  # type: ignore[arg-type]
    with pytest.raises(TypeError):
        Mulberry32(1.5)  # type: ignore[arg-type]


def test_set_state_rejects_non_int_and_bool():
    rng = Mulberry32(3)
    with pytest.raises(TypeError):
        rng.set_state(True)  # type: ignore[arg-type]
    with pytest.raises(TypeError):
        rng.set_state(1.5)  # type: ignore[arg-type]
    with pytest.raises(TypeError):
        rng.set_state("1")  # type: ignore[arg-type]
    # Rejected calls must not disturb the current state.
    assert rng.get_state() == 3


def test_randoms_zero_returns_empty_float64_and_keeps_state():
    rng = Mulberry32(7)
    out = rng.randoms(0)
    assert out.shape == (0,)
    assert out.dtype == np.float64
    assert rng.get_state() == 7
