"""Model library access.

Usage::

    from uca_engine.models import get_model, GameOfLife, list_models
"""

from __future__ import annotations

from ..core.spec import load_library

_LIB = load_library()


def list_models() -> list[dict]:
    """Return lightweight metadata for every model in the shared library."""
    return [
        {
            "id": m["id"],
            "name": m["name"],
            "category": m.get("category", "custom"),
            "dimensions": m["dimensions"],
            "states": m["states"],
            "description": m.get("description", ""),
        }
        for m in sorted(_LIB.values(), key=lambda x: (x.get("category", ""), x["name"]))
    ]


def get_model(model_id: str) -> dict:
    """Return a validated model definition by id."""
    if model_id not in _LIB:
        raise KeyError(f"unknown model {model_id!r}; available: {sorted(_LIB)}")
    return dict(_LIB[model_id])


class _ModelRef:
    """Declarative handle so ``Simulation(model=GameOfLife())`` works."""

    id: str = ""

    def __init__(self, **overrides):
        self._definition = get_model(self.id)
        if overrides:
            self._definition = {**self._definition, **overrides}

    def to_dict(self) -> dict:
        return dict(self._definition)

    def __repr__(self) -> str:
        return f"<{type(self).__name__} {self.id}>"


def _class_name(model_id: str) -> str:
    """Turn a model id into a class name.

    Most ids are regular (``game_of_life`` -> ``GameOfLife``) but a few are not,
    so irregular names are listed explicitly rather than guessed at. Every entry
    here is covered by ``tests/test_models_module.py``.
    """
    if model_id in _NAME_OVERRIDES:
        return _NAME_OVERRIDES[model_id]
    return "".join(part.capitalize() for part in model_id.split("_"))


_NAME_OVERRIDES = {
    "highlife": "HighLife",
    "rule30": "Rule30",
    "rule90": "Rule90",
    "rule110": "Rule110",
    "rule184": "Rule184",
}


def _make(model_id: str):
    return type(_class_name(model_id), (_ModelRef,), {"id": model_id})


for _m in _LIB.values():
    _cls = _make(_m["id"])
    globals()[_cls.__name__] = _cls

# Do not leave the loop temporaries behind: ``_cls`` is a real class and would
# otherwise show up as a phantom export.
del _cls, _m

GameOfLife = globals()["GameOfLife"]
HighLife = globals()["HighLife"]

__all__ = ["list_models", "get_model"] + sorted(
    n
    for n, v in globals().items()
    if isinstance(v, type) and issubclass(v, _ModelRef) and v is not _ModelRef
)
