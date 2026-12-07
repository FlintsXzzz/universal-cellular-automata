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
