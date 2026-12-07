"""The ``uca_engine.models`` package exposes one class per library model.

This module existed untested at first, and it was broken: ``highlife`` produced a
class named ``Highlife`` while the module hardcoded an alias for ``HighLife``,
so importing the package raised ``KeyError``. Nothing imported it — the tests and
the CLI both went through ``core.spec`` — so the suite stayed green.

These tests exist so that cannot happen again.
"""

from __future__ import annotations

import pytest

import uca_engine.models as models_module
from uca_engine import Simulation
from uca_engine.models import GameOfLife, HighLife, _ModelRef, get_model, list_models


def test_module_imports_and_exports_a_class_per_model():
    ids = [m["id"] for m in list_models()]
    assert len(ids) >= 20
    exported = {
        name
        for name, value in vars(models_module).items()
        if isinstance(value, type)
        and issubclass(value, _ModelRef)
        and value is not _ModelRef
    }
    assert len(exported) == len(ids), f"{len(exported)} classes for {len(ids)} models"


@pytest.mark.parametrize("model_id", [m["id"] for m in list_models()])
def test_every_model_has_a_usable_class(model_id):
    class_name = models_module._class_name(model_id)
    cls = getattr(models_module, class_name, None)
    assert cls is not None, f"{model_id} should be exposed as {class_name}"
    assert issubclass(cls, _ModelRef)
    assert cls.id == model_id

    ref = cls()
    definition = ref.to_dict()
    assert definition["id"] == model_id
    assert definition["name"] == get_model(model_id)["name"]


@pytest.mark.parametrize("model_id", [m["id"] for m in list_models()])
def test_simulation_accepts_every_model_class(model_id):
    cls = getattr(models_module, models_module._class_name(model_id))
    shape = (24,) if get_model(model_id)["dimensions"] == 1 else (16, 16)
    sim = Simulation(cls(), shape=list(shape), seed=5)
    sim.randomize(0.3)
    sim.step()
    assert sim.generation == 1
    assert sim.grid.shape == shape


def test_irregular_names_are_spelled_correctly():
    assert models_module._class_name("highlife") == "HighLife"
    assert models_module._class_name("game_of_life") == "GameOfLife"
    assert models_module._class_name("brians_brain") == "BriansBrain"
    assert HighLife().to_dict()["id"] == "highlife"
    assert GameOfLife().to_dict()["id"] == "game_of_life"


def test_overrides_are_applied():
    life = GameOfLife(boundary="periodic")
    assert life.to_dict()["boundary"] == "periodic"
    # the override must not leak into the shared library
    assert get_model("game_of_life")["boundary"] == "dead"


def test_unknown_model_class_raises():
    class Nope(_ModelRef):
        id = "does_not_exist"

    with pytest.raises(KeyError, match="unknown model"):
        Nope()


def test_model_class_override_cannot_break_the_dtype_contract():
    from uca_engine.core.grid import SpecError

    with pytest.raises(SpecError) as ei:
        Simulation(GameOfLife(dtype="float32"), shape=(4, 4))
    assert ei.value.path == "dtype"
