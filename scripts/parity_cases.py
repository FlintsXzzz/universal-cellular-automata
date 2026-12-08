"""Deterministic parity case generator for the cross-engine matrix.

Cases are plain JSON: a validated-shaped model dict (without ``_offsets``),
an explicit initial grid, a seed and a generation count. Both engines and the
naive reference receive exactly the same initial data, so initialization is
tested separately and cannot mask rule/boundary/update divergences.

Usage:
    python scripts/parity_cases.py <out.json>

This module has no third-party dependencies and does not import ``uca_engine``.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODELS = ROOT / "shared" / "models"

CORE_MODELS = [
    "game_of_life",
    "highlife",
    "seeds",
    "day_and_night",
    "brians_brain",
    "star_wars",
    "immigration",
    "rule30",
    "rule90",
    "rule110",
    "rule184",
    "cyclic",
    "forest_fire",
    "majority",
    "excitable_media",
    "totalistic_demo",
    "epidemic_sir",
    "rock_paper_scissors",
    "vegetation",
    "lenia",
]

# Models whose native update mode is cell-wise (immediate visibility).
CELLWISE_RULES = [
    "game_of_life",
    "highlife",
    "seeds",
    "day_and_night",
    "brians_brain",
    "star_wars",
    "immigration",
    "rule30",
    "rule90",
    "rule110",
    "rule184",
    "cyclic",
    "forest_fire",
    "majority",
    "excitable_media",
    "totalistic_demo",
    "epidemic_sir",
    "rock_paper_scissors",
    "vegetation",
]


def load_model(model_id: str) -> dict:
    path = MODELS / f"{model_id}.json"
    if not path.exists():
        raise FileNotFoundError(path)
    raw = json.loads(path.read_text())
    raw.pop("_offsets", None)
    return raw


def variant(model_id: str, **overrides) -> dict:
    m = load_model(model_id)
    m.update(overrides)
    return m


def variant_dict(model: dict, **overrides) -> dict:
    m = json.loads(json.dumps(model))
    m.update(overrides)
    return m


def totalistic_table(states: int, offsets: int) -> list:
    """Contract-valid totalistic table for a given state count and offset count."""
    return [i % states for i in range(offsets * (states - 1) + 1)]


def deterministic_grid(
    n: int, states: int, seed: int, *, float32: bool = False, fill: int = 7
) -> list:
    """Small deterministic pseudo-random grid, independent of either engine."""
    out = []
    x = (seed * 2654435761 + 0x9E3779B9) & 0xFFFFFFFF
    for _ in range(n):
        x = (x * 1664525 + 1013904223) & 0xFFFFFFFF
        if float32:
            out.append(round(((x >> 8) / float(1 << 24)) * 0.9, 6))
        elif (x % 20) < fill and states > 2:
            out.append(1 + ((x >> 13) % (states - 1)))
        elif (x % 20) < fill:
            out.append(1)
        else:
            out.append(0)
    return out


def make_case(
    case_id,
    model,
    shape,
    generations,
    seed,
    *,
    float32=False,
    fill=7,
    initial=None,
    category="rule",
    note="",
    dtype=None,
    update=None,
    boundary=None,
    init=None,
    unsupported=None,
):
    n = 1
    for s in shape:
        n *= s
    states = int(model.get("states", 2))
    if initial is None and init is None and unsupported is None:
        initial = deterministic_grid(n, states, seed, float32=float32, fill=fill)
    return {
        "id": case_id,
        "category": category,
        "note": note,
        "rule": model["rule"]["type"],
        "model_id": model.get("id"),
        "model": model,
        "shape": list(shape),
        "generations": int(generations),
        "seed": int(seed),
        "dtype": dtype or model.get("dtype", "int32"),
        "update": update or model.get("update"),
        "boundary": boundary or model.get("boundary"),
        "initial": initial,
        "init": init,
        "unsupported": unsupported,
    }


def build_cases() -> list[dict]:
    cases: list[dict] = []

    # ---------------------------------------------------------------- core rules
    for mid in CORE_MODELS:
        model = load_model(mid)
        dims = int(model["dimensions"])
        if dims == 1:
            shape = [33]
        elif dims == 2:
            shape = [10, 10]
        else:
            shape = [4, 4, 4]
        n = 1
        for s in shape:
            n *= s
        is_float = model.get("dtype") == "float32"
        bg = float(model.get("background", 0))
        states = int(model["states"])
        init = []
        for i, v in enumerate(deterministic_grid(n, states, 101, float32=is_float)):
            if is_float:
                init.append(v)
            elif bg != 0 and i % 17 == 0:
                init.append(int(bg))
            else:
                init.append(v)
        cases.append(
            make_case(
                f"core-{mid}",
                model,
                shape,
                5,
                101,
                float32=is_float,
                initial=init,
                category="core",
                note="native configuration of a library model",
            )
        )

    # ------------------------------------------------------------ boundary matrix
    boundary_rules = [
        "game_of_life",
        "totalistic_demo",
        "cyclic",
        "majority",
        "forest_fire",
        "immigration",
        "lenia",
    ]
    for mid in boundary_rules:
        model = load_model(mid)
        is_float = model.get("dtype") == "float32"
        states = int(model["states"])
        init = deterministic_grid(64, states, 211, float32=is_float, fill=9)
        for boundary in ("periodic", "dead", "reflective", "clamp"):
            cases.append(
                make_case(
                    f"boundary-{mid}-{boundary}",
                    variant(mid, boundary=boundary, update="synchronous"),
                    [8, 8],
                    5,
                    211,
                    float32=is_float,
                    initial=init,
                    category="boundary",
                    boundary=boundary,
                )
            )

    # -------------------------------------------------------------- update matrix
    update_rules = [
        "game_of_life",
        "totalistic_demo",
        "cyclic",
        "majority",
        "epidemic_sir",
        "vegetation",
        "forest_fire",
        "rock_paper_scissors",
    ]
    for mid in update_rules:
        model = load_model(mid)
        states = int(model["states"])
        init = deterministic_grid(64, states, 307, fill=9)
        for boundary in ("dead", "periodic"):
            for update in ("sequential", "random"):
                cases.append(
                    make_case(
                        f"update-{mid}-{boundary}-{update}",
                        variant(mid, update=update, boundary=boundary),
                        [8, 8],
                        4,
                        307,
                        initial=init,
                        category="update",
                        update=update,
                        boundary=boundary,
                    )
                )

    # ----------------------------------------------------------- dimension matrix
    cases.append(
        make_case(
            "dim-1d-rule30",
            load_model("rule30"),
            [33],
            6,
            401,
            category="dimension",
        )
    )
    cases.append(
        make_case(
            "dim-1d-vonneumann",
            variant("rule90", neighborhood={"type": "von_neumann", "radius": 1}),
            [33],
            6,
            401,
            category="dimension",
        )
    )
    cases.append(
        make_case(
            "dim-2d-gol",
            load_model("game_of_life"),
            [8, 8],
            6,
            401,
            category="dimension",
        )
    )
    cases.append(
        make_case(
            "dim-3d-gol",
            variant(
                "game_of_life",
                dimensions=3,
                defaultSize={"depth": 4, "height": 4, "width": 4},
            ),
            [4, 4, 4],
            5,
            401,
            category="dimension",
            note="3D support exercised with a Life rule and 3D Moore kernel",
        )
    )
    cases.append(
        make_case(
            "dim-3d-totalistic",
            variant(
                "totalistic_demo",
                dimensions=3,
                defaultSize={"depth": 3, "height": 4, "width": 4},
                rule={
                    "type": "totalistic",
                    "include_center": False,
                    "table": totalistic_table(3, 26),
                },
            ),
            [3, 4, 4],
            5,
            409,
            category="dimension",
        )
    )
    # 6-neighbour (face) 3D kernel via custom offsets
    face_offsets = [[0, 0, -1], [0, 0, 1], [0, -1, 0], [0, 1, 0], [-1, 0, 0], [1, 0, 0]]
    cases.append(
        make_case(
            "dim-3d-custom-face",
            variant(
                "game_of_life",
                dimensions=3,
                defaultSize={"depth": 4, "height": 4, "width": 4},
                neighborhood={"type": "custom", "offsets": face_offsets},
            ),
            [4, 4, 4],
            5,
            419,
            category="dimension",
        )
    )

    # ------------------------------------------------------------- dtype / errors
    cases.append(
        make_case(
            "dtype-float-lenia-dead",
            variant("lenia", boundary="dead"),
            [10, 10],
            4,
            503,
            float32=True,
            category="dtype",
        )
    )
    cases.append(
        make_case(
            "dtype-float-lenia-periodic",
            variant("lenia", boundary="periodic"),
            [10, 10],
            4,
            503,
            float32=True,
            category="dtype",
        )
    )
    cases.append(
        make_case(
            "dtype-float-lenia-clamp",
            variant("lenia", boundary="clamp"),
            [10, 10],
            4,
            503,
            float32=True,
            category="dtype",
        )
    )
    cases.append(
        make_case(
            "dtype-float-lenia-reflective",
            variant("lenia", boundary="reflective"),
            [10, 10],
            4,
            503,
            float32=True,
            category="dtype",
        )
    )

    # ----------------------------------------------------------- edge geometries
    for shape in ([1], [1, 1], [1, 5], [5, 1], [2, 2]):
        dims = len(shape)
        model = load_model("game_of_life")
        if dims != 2:
            model = variant("game_of_life", dimensions=dims)
        n = 1
        for s in shape:
            n *= s
        cases.append(
            make_case(
                "edge-shape-" + "x".join(str(s) for s in shape),
                model,
                shape,
                4,
                601,
                fill=10,
                category="edge",
                note="grid smaller than or equal to the neighbourhood radius",
            )
        )

    # radius 2 kernel on a tiny grid
    cases.append(
        make_case(
            "edge-radius2",
            variant("game_of_life", neighborhood={"type": "moore", "radius": 2}),
            [6, 6],
            4,
            607,
            category="edge",
        )
    )

    # ------------------------------------------------------------- background != 0
    cases.append(
        make_case(
            "edge-background-dead",
            variant("game_of_life", boundary="dead", background=1),
            [8, 8],
            4,
            613,
            category="edge",
            note="non-zero background with the dead boundary",
        )
    )
    cases.append(
        make_case(
            "edge-background-totalistic",
            variant("totalistic_demo", boundary="dead", background=1),
            [8, 8],
            4,
            617,
            category="edge",
        )
    )

    # --------------------------------------------------------------- expression
    def expr_case(case_id, source, shape, update, boundary="dead", gens=4, seed=701):
        model = {
            # Model ids follow the shared schema (^[a-z0-9_]+$); case ids may
            # keep hyphens for readability.
            "id": case_id.replace("-", "_"),
            "name": case_id,
            "dimensions": len(shape),
            "states": 2,
            "dtype": "int32",
            "neighborhood": {"type": "moore", "radius": 1},
            "boundary": boundary,
            "update": update,
            "background": 0,
            "rule": {"type": "expression", "source": source},
        }
        return make_case(
            case_id,
            model,
            shape,
            gens,
            seed,
            category="expression",
            update=update,
            boundary=boundary,
        )

    expr_cases = [
        ("expr-n", "if(n == 3, 1, s)", [8, 8], "synchronous"),
        ("expr-t", "if(t == 3, 1, s)", [8, 8], "synchronous"),
        ("expr-g", "if(g == 0, 1, s)", [8, 8], "synchronous"),
        ("expr-coords", "if(x == y, 1, 0)", [8, 8], "synchronous"),
        ("expr-z", "if(z == 0, s, 0)", [3, 4, 4], "synchronous"),
        ("expr-constants", "if(pi > 3 and e > 2, 1, 0)", [8, 8], "synchronous"),
        (
            "expr-and-or-not",
            "if((n > 1 or t > 2) and not (s == 0), 1, 0)",
            [8, 8],
            "synchronous",
        ),
        ("expr-divzero", "if(s / 0 == 0, 1, 0)", [8, 8], "synchronous"),
        ("expr-seq", "if(n >= 2, 1, 0)", [6, 6], "sequential"),
        ("expr-rand", "if(n >= 2, 1, 0)", [6, 6], "random"),
        ("expr-periodic", "if(n == 2, 1, s)", [8, 8], "synchronous"),
        ("expr-r-sync", "if(r() < 0.5, 1, s)", [6, 6], "synchronous"),
        ("expr-r-seq", "if(r() < 0.5, 1, s)", [6, 6], "sequential"),
        ("expr-r-random", "if(r() < 0.5, 1, s)", [6, 6], "random"),
    ]
    for cid, src, shape, update in expr_cases:
        boundary = "periodic" if cid == "expr-periodic" else "dead"
        cases.append(expr_case(cid, src, shape, update, boundary=boundary))

    # ------------------------------------------------- expression, expanded (V2)
    expr_extra = [
        ("expr-eager-and-r", "(s == 0) and (r() < 1)", [6, 6], "synchronous"),
        ("expr-eager-and-r-seq", "(s == 0) and (r() < 1)", [6, 6], "sequential"),
        ("expr-eager-and-r-random", "(s == 0) and (r() < 1)", [6, 6], "random"),
        ("expr-eager-or-r", "(r() < 0.5) or (s == 1)", [6, 6], "synchronous"),
        ("expr-eager-not-r", "not ((s == 0) and (r() < 0.5))", [6, 6], "synchronous"),
        ("expr-arith", "if(((s + 2) * 3) % 4 == 2, 1, s)", [8, 8], "synchronous"),
        (
            "expr-mod-negative-divisor",
            "if((-2) % (-3) == -2 and 2 % (-3) == -1, 1, 0)",
            [8, 8],
            "synchronous",
        ),
        ("expr-div", "if((t / 2) >= 1, 1, 0)", [8, 8], "synchronous"),
        (
            "expr-compare-chainless",
            "if(n >= 2 and t <= 8 and s != 1, 1, 0)",
            [8, 8],
            "synchronous",
        ),
        (
            "expr-functions",
            "if(min(2, 3) == 2 and max(2, 3) == 3 and floor(1.9) == 1 and abs(0 - 1) == 1, 1, 0)",
            [8, 8],
            "synchronous",
        ),
        ("expr-r-var", "if(r < 0.5, s, 0)", [8, 8], "synchronous"),
        ("expr-1d-coords", "if(x == g, 1, 0)", [12], "synchronous"),
        ("expr-3d-noncubic", "if(z == 1 and y == 2, 1, 0)", [3, 4, 5], "synchronous"),
    ]
    for cid, src, shape, update in expr_extra:
        cases.append(expr_case(cid, src, shape, update))

    # ------------------------------------------- immediate visibility, V2 rules
    immediate = [
        ("brians_brain", [8, 8], 14),
        ("star_wars", [8, 8], 14),
        ("excitable_media", [8, 8], 12),
        ("rule30", [33], 10),
        ("rule110", [33], 10),
    ]
    for mid, shape, fill in immediate:
        model = load_model(mid)
        states = int(model["states"])
        n = 1
        for s in shape:
            n *= s
        init = deterministic_grid(n, states, 907, fill=fill)
        for boundary in ("dead", "periodic"):
            for update in ("sequential", "random"):
                cases.append(
                    make_case(
                        f"immediate-{mid}-{boundary}-{update}",
                        variant(mid, boundary=boundary, update=update),
                        shape,
                        4,
                        907,
                        initial=init,
                        category="immediate",
                        update=update,
                        boundary=boundary,
                        note="adversarial order-sensitive initial grid",
                    )
                )

    # ---------------------------------------------------------- 3D expansion (V2)
    def v3(model_id, shape, **overrides):
        base = {"depth": shape[0], "height": shape[1], "width": shape[2]}
        return variant(model_id, dimensions=3, defaultSize=base, **overrides)

    cases.extend(
        [
            make_case(
                "dim-3d-noncubic-gol-dead",
                v3("game_of_life", [3, 4, 5], boundary="dead"),
                [3, 4, 5],
                4,
                1009,
                category="dimension",
            ),
            make_case(
                "dim-3d-noncubic-gol-periodic",
                v3("game_of_life", [3, 4, 5], boundary="periodic"),
                [3, 4, 5],
                4,
                1009,
                category="dimension",
            ),
            make_case(
                "dim-3d-noncubic-totalistic",
                v3(
                    "totalistic_demo",
                    [3, 4, 5],
                    boundary="periodic",
                    rule={
                        "type": "totalistic",
                        "include_center": False,
                        "table": totalistic_table(3, 26),
                    },
                ),
                [3, 4, 5],
                4,
                1013,
                category="dimension",
            ),
            make_case(
                "dim-3d-noncubic-custom",
                v3(
                    "game_of_life",
                    [3, 4, 5],
                    boundary="periodic",
                    neighborhood={"type": "custom", "offsets": face_offsets},
                ),
                [3, 4, 5],
                4,
                1019,
                category="dimension",
            ),
        ]
    )

    # ----------------------------------------------------- periodic halo (V2)
    for shape in ([1, 1], [1, 2], [2, 1], [2, 2], [3, 1]):
        n = 1
        for s in shape:
            n *= s
        for update in ("sequential", "random"):
            cases.append(
                make_case(
                    f"halo-{'x'.join(map(str, shape))}-periodic-{update}",
                    variant("game_of_life", boundary="periodic", update=update),
                    shape,
                    3,
                    1103,
                    fill=10,
                    initial=deterministic_grid(n, 2, 1103, fill=10),
                    category="halo",
                    update=update,
                    boundary="periodic",
                )
            )
    # neighbourhood radius exceeds the grid dimension
    for shape in ([2, 2], [3, 3]):
        n = shape[0] * shape[1]
        cases.append(
            make_case(
                f"halo-radius2-{'x'.join(map(str, shape))}-periodic-sequential",
                variant(
                    "game_of_life",
                    boundary="periodic",
                    update="sequential",
                    neighborhood={"type": "moore", "radius": 2},
                ),
                shape,
                3,
                1109,
                initial=deterministic_grid(n, 2, 1109, fill=12),
                category="halo",
                update="sequential",
                boundary="periodic",
                note="padding larger than the grid dimension",
            )
        )
    cases.append(
        make_case(
            "halo-3d-2x3x4-periodic-sequential",
            v3("game_of_life", [2, 3, 4], boundary="periodic", update="sequential"),
            [2, 3, 4],
            3,
            1117,
            initial=deterministic_grid(24, 2, 1117, fill=12),
            category="halo",
            update="sequential",
            boundary="periodic",
        )
    )
    cases.append(
        make_case(
            "halo-3d-2x3x4-periodic-random",
            v3("game_of_life", [2, 3, 4], boundary="periodic", update="random"),
            [2, 3, 4],
            3,
            1117,
            initial=deterministic_grid(24, 2, 1117, fill=12),
            category="halo",
            update="random",
            boundary="periodic",
        )
    )

    # ------------------------------------------------- float32 expansion (V2)
    lenia_alt = load_model("lenia")
    lenia_alt["rule"] = dict(lenia_alt["rule"])
    lenia_alt["rule"].update({"radius": 5, "mu": 0.3, "sigma": 0.05, "dt": 0.2})
    cases.append(
        make_case(
            "dtype-float-continuous-alt-dead",
            variant_dict(lenia_alt, boundary="dead"),
            [9, 7],
            5,
            1201,
            float32=True,
            category="dtype",
            note="second continuous parameterisation, non-square grid",
        )
    )
    cases.append(
        make_case(
            "dtype-float-vegetation-dead",
            variant("vegetation", dtype="float32", boundary="dead"),
            [8, 8],
            4,
            1213,
            category="dtype",
            note="integer-valued stochastic states stored as float32",
            unsupported=(
                "vegetation is a discrete rule; SEMANTICS §1 requires int32 "
                "(float32 is reserved for continuous models)"
            ),
        )
    )
    cases.append(
        make_case(
            "dtype-float-epidemic-periodic",
            variant("epidemic_sir", dtype="float32", boundary="periodic"),
            [8, 8],
            4,
            1217,
            category="dtype",
            note="integer-valued stochastic states stored as float32",
            unsupported=(
                "epidemic is a discrete rule; SEMANTICS §1 requires int32 "
                "(float32 is reserved for continuous models)"
            ),
        )
    )

    # -------------------------------------------------------- stochastic draw order
    for mid in ("forest_fire", "epidemic_sir", "vegetation"):
        model = load_model(mid)
        cases.append(
            make_case(
                f"prng-{mid}",
                model,
                [8, 8],
                6,
                811,
                fill=10,
                category="prng",
                note="arrays of PRNG draws consumed per generation",
            )
        )

    # -------------------------------------------------------- initialization parity
    # Explicit init configs; runners return the single initialized frame.
    init_cases = [
        ("init-empty-gol", "game_of_life", [8, 8], {"type": "empty"}, 1301),
        (
            "init-uniform-gol",
            "game_of_life",
            [8, 8],
            {"type": "uniform", "value": 1},
            1303,
        ),
        (
            "init-random-gol",
            "game_of_life",
            [8, 8],
            {"type": "random", "density": 0.3},
            1307,
        ),
        (
            "init-random-states-gol-d1",
            "game_of_life",
            [8, 8],
            {"type": "random_states", "density": 1.0},
            1309,
        ),
        (
            "init-random-states-gol-d05",
            "game_of_life",
            [8, 8],
            {"type": "random_states", "density": 0.5},
            1311,
        ),
        (
            "init-random-states-brain",
            "brians_brain",
            [8, 8],
            {"type": "random_states", "density": 1.0},
            1313,
        ),
        (
            "init-random-states-brain-d04",
            "brians_brain",
            [8, 8],
            {"type": "random_states", "density": 0.4},
            1317,
        ),
        (
            "init-centered-gol",
            "game_of_life",
            [8, 8],
            {"type": "centered", "width": 3, "height": 3, "value": 1},
            1319,
        ),
        (
            "init-centered-gol-clipped",
            "game_of_life",
            [8, 8],
            {"type": "centered", "width": 20, "height": 20, "value": 1},
            1321,
        ),
        (
            "init-centered-rule30",
            "rule30",
            [33],
            {"type": "centered", "width": 5, "value": 1},
            1323,
        ),
        (
            "init-centered-rule30-clipped",
            "rule30",
            [33],
            {"type": "centered", "width": 100, "value": 1},
            1327,
        ),
        (
            "init-pattern-glider",
            "game_of_life",
            [8, 8],
            {"type": "pattern", "name": "glider", "x": 1, "y": 1},
            1329,
        ),
        (
            "init-pattern-blinker",
            "game_of_life",
            [8, 8],
            {"type": "pattern", "name": "blinker", "x": 2, "y": 2},
            1331,
        ),
        (
            "init-pattern-clipped",
            "game_of_life",
            [8, 8],
            {"type": "pattern", "name": "glider", "x": 6, "y": 6},
            1333,
        ),
        (
            "init-noise-lenia",
            "lenia",
            [9, 7],
            {"type": "noise", "amplitude": 0.5},
            1337,
        ),
        (
            "init-noise-lenia-full",
            "lenia",
            [9, 7],
            {"type": "noise", "amplitude": 1.0},
            1339,
        ),
        (
            "init-uniform-lenia",
            "lenia",
            [9, 7],
            {"type": "uniform", "value": 0.25},
            1341,
        ),
        (
            "init-random-rule30",
            "rule30",
            [33],
            {"type": "random", "density": 0.4},
            1343,
        ),
    ]
    for cid, mid, shape, init, seed in init_cases:
        model = load_model(mid)
        cases.append(
            make_case(
                cid,
                model,
                shape,
                0,
                seed,
                init=init,
                category="initialization",
                note=f"initialization {init['type']}",
            )
        )

    # Explicitly out of contract; recorded as UNSUPPORTED, never compared.
    unsupported_init = [
        (
            "init-unsupported-3d-centered",
            "game_of_life",
            [3, 4, 4],
            {"type": "centered", "width": 2, "height": 2, "value": 1},
            "centered is defined only for 1D and 2D grids",
        ),
        (
            "init-unsupported-int-noise",
            "game_of_life",
            [8, 8],
            {"type": "noise", "amplitude": 0.5},
            "noise is defined only for continuous (float32) models",
        ),
        (
            "init-unsupported-3d-pattern",
            "game_of_life",
            [3, 4, 4],
            {"type": "pattern", "name": "glider", "x": 1, "y": 1},
            "patterns are defined only for 2D grids",
        ),
    ]
    for cid, mid, shape, init, reason in unsupported_init:
        model = load_model(mid)
        if len(shape) == 3:
            model = variant_dict(
                model,
                dimensions=3,
                defaultSize={"depth": shape[0], "height": shape[1], "width": shape[2]},
            )
        cases.append(
            make_case(
                cid,
                model,
                shape,
                0,
                1351,
                init=init,
                unsupported=reason,
                category="initialization",
                note="out-of-contract initialization",
            )
        )

    # ------------------------------- targeted boundary/update/dimension gaps (V3)
    # Rule families that the earlier matrix never exercised with a given
    # boundary, update mode or dimension (audit finding C4).
    for cid, model, shape, gens, seed in [
        (
            "gap-clamp-elementary-rule30",
            variant("rule30", boundary="clamp"),
            [12],
            5,
            1301,
        ),
        (
            "gap-clamp-elementary-rule110",
            variant("rule110", boundary="clamp"),
            [12],
            5,
            1303,
        ),
        (
            "gap-clamp-generations",
            variant("brians_brain", boundary="clamp"),
            [8, 8],
            5,
            1307,
        ),
        (
            "gap-clamp-generations-seq",
            variant("brians_brain", boundary="clamp", update="sequential"),
            [8, 8],
            5,
            1309,
        ),
        (
            "gap-reflective-generations",
            variant("brians_brain", boundary="reflective"),
            [8, 8],
            5,
            1311,
        ),
        (
            "gap-seq-immigration-dead",
            variant("immigration", update="sequential"),
            [8, 8],
            4,
            1313,
        ),
        (
            "gap-seq-immigration-periodic",
            variant("immigration", update="sequential", boundary="periodic"),
            [8, 8],
            4,
            1317,
        ),
        (
            "gap-random-majority-dead",
            variant("majority", update="random"),
            [8, 8],
            4,
            1319,
        ),
        (
            "gap-random-majority-clamp",
            variant("majority", update="random", boundary="clamp"),
            [8, 8],
            4,
            1321,
        ),
        (
            "gap-3d-generations-dead",
            v3("brians_brain", [3, 4, 4], boundary="dead"),
            [3, 4, 4],
            4,
            1327,
        ),
        (
            "gap-3d-generations-periodic",
            v3("brians_brain", [3, 4, 4], boundary="periodic"),
            [3, 4, 4],
            4,
            1329,
        ),
    ]:
        cases.append(make_case(cid, model, shape, gens, seed, category="gap"))

    cases.append(
        expr_case(
            "gap-clamp-expression",
            "if(n >= 2, 1, s)",
            [8, 8],
            "synchronous",
            boundary="clamp",
        )
    )
    cases.append(
        expr_case(
            "gap-reflective-expression",
            "if(n >= 2, 1, s)",
            [8, 8],
            "synchronous",
            boundary="reflective",
        )
    )
    cases.append(
        expr_case(
            "gap-reflective-expression-seq",
            "if(n >= 2, 1, s)",
            [8, 8],
            "sequential",
            boundary="reflective",
        )
    )
    cases.append(
        expr_case(
            "gap-clamp-expression-random",
            "if(n >= 2, 1, s)",
            [8, 8],
            "random",
            boundary="clamp",
        )
    )
    cases.append(
        expr_case(
            "gap-3d-expression", "if(z == 1 and y == 2, 1, 0)", [3, 4, 4], "synchronous"
        )
    )
    cases.append(
        expr_case(
            "gap-3d-expression-periodic",
            "if(z == 1 and y == 2, 1, 0)",
            [3, 4, 4],
            "synchronous",
            boundary="periodic",
        )
    )

    # ------------------------------------------------------- history / reset parity
    # These are not frame comparisons; they are recorded metadata checks.
    return cases


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("usage: parity_cases.py <out.json>", file=sys.stderr)
        return 2
    cases = build_cases()
    Path(argv[1]).write_text(json.dumps({"cases": cases}, separators=(",", ":")))
    print(f"wrote {len(cases)} cases to {argv[1]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
