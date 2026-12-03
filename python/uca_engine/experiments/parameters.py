"""Apply dotted-path parameter overrides to a model dict."""

from __future__ import annotations

import copy
from typing import Any

from ..core.grid import SpecError

__all__ = ["set_parameter"]


def set_parameter(model_dict: dict, dotted_path: str, value: Any) -> dict:
    """Return a deep copy of ``model_dict`` with ``dotted_path`` set to ``value``.

    Supported paths include ``rule.parameters.foo`` and ``rule.theta`` style
    nested keys, e.g. ``rule.growth`` or ``rule.parameters.wind``.

    Raises
    ------
    SpecError
        With code ``bad_parameter_path`` when any segment of the path is absent.
    """
    path = [seg for seg in str(dotted_path).split(".") if seg != ""]
    if not path:
        raise SpecError("bad_parameter_path", "empty parameter path", "parameters")
    target = ".".join(path)
    obj = copy.deepcopy(model_dict)
    cur: Any = obj
    for key in path[:-1]:
        nxt = cur.get(key) if isinstance(cur, dict) else None
        if not isinstance(nxt, dict):
            raise SpecError(
                "bad_parameter_path",
                f"parameter path {dotted_path!r} not found",
                target,
            )
        cur = nxt
    leaf = path[-1]
    if not isinstance(cur, dict) or leaf not in cur:
        raise SpecError(
            "bad_parameter_path",
            f"parameter path {dotted_path!r} not found",
            target,
        )
    cur[leaf] = value
    return obj
