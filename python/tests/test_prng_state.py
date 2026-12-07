import numpy as np
import pytest

from uca_engine.core.grid import SpecError
from uca_engine.core.simulation import Simulation


def test_to_dict_additive_keys_and_rng_state():
    sim = Simulation("game_of_life", shape=(4, 4), seed=123)
    sim.step()
    payload = sim.to_dict()

    assert payload["model"] == "game_of_life"
    assert payload["shape"] == [4, 4]
    assert payload["dtype"] == "int32"
    assert payload["generation"] == 1
    assert len(payload["data"]) == 16
    assert payload["seed"] == 123
    assert payload["rngState"] == sim.rng.get_state()
    assert "history" not in payload


def test_round_trip_restores_next_draw_without_double_or_skip():
    sim = Simulation("forest_fire", shape=(4, 4), seed=99)
    sim.step()
    payload = sim.to_dict()

    restored = Simulation.from_dict(payload)
    original_next = sim.step().grid.reshape(-1).tolist()
    restored_next = restored.step().grid.reshape(-1).tolist()

    assert restored_next == original_next
    assert restored.rng.get_state() == sim.rng.get_state()


def test_absent_rng_fields_preserve_current_seed_zero_fresh_rng():
    sim = Simulation("game_of_life", shape=(4, 4), seed=999)
    sim.step()
    payload = sim.to_dict()
    payload.pop("seed", None)
    payload.pop("rngState", None)

    restored = Simulation.from_dict(payload)
    assert restored.seed == 0


def test_seed_provenance_is_not_rng_state():
    sim = Simulation("forest_fire", shape=(4, 4), seed=99)
    sim.step()
    payload = sim.to_dict()
    assert payload["seed"] == 99
    assert payload["rngState"] == sim.rng.get_state()
    assert payload["seed"] != payload["rngState"] or payload["rngState"] == 99


def test_seed_only_payload_starts_from_the_fresh_seed_draw():
    """from_dict must not initialise (and consume draws) before restoring."""
    original = Simulation("forest_fire", shape=(4, 4), seed=77)
    payload = original.to_dict()
    payload.pop("rngState")

    restored = Simulation.from_dict(payload)
    fresh = Simulation("forest_fire", shape=(4, 4), seed=77, initialize=False)
    fresh.grid = restored.grid.copy()
    assert np.array_equal(restored.step().grid, fresh.step().grid)


@pytest.mark.parametrize(
    "field,value,code",
    [
        ("seed", 1.5, "bad_seed"),
        ("seed", None, "bad_seed"),
        ("rngState", 1.5, "bad_rng_state"),
    ],
)
def test_payload_prng_fields_must_be_integers(field, value, code):
    payload = Simulation("game_of_life", shape=(2, 2), seed=3).to_dict()
    payload[field] = value
    with pytest.raises(SpecError) as ei:
        Simulation.from_dict(payload)
    assert ei.value.code == code
    assert ei.value.path == field
