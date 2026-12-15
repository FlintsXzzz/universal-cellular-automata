"""Expression rule: parsing, precedence, and equivalence with built-in rules."""

from __future__ import annotations

import numpy as np
import pytest

from uca_engine import Simulation
from uca_engine.core.grid import SpecError
from uca_engine.rules.expression import MAX_DEPTH, compile_expression


def expr_model(source: str, **kw):
    m = {
        "id": "expr_test",
        "name": "Expression Test",
        "dimensions": 2,
        "states": 2,
        "neighborhood": {"type": "moore", "radius": 1},
        "boundary": "dead",
        "update": "synchronous",
        "rule": {"type": "expression", "source": source},
        "initialization": {"type": "empty"},
    }
    m.update(kw)
    return m


def test_expression_reproduces_game_of_life():
    """`if(n==3,1,if(n==2 and s==1,1,0))` must equal the built-in B3/S23 rule."""
    a = Simulation("game_of_life", shape=(20, 20), seed=4)
    b = Simulation(
        expr_model("if(n==3, 1, if(n==2 and s==1, 1, 0))"), shape=(20, 20), seed=4
    )
    b.grid = a.grid.copy()
    assert np.array_equal(a.grid, b.grid)
    for _ in range(15):
        a.step()
        b.step()
        assert np.array_equal(a.grid, b.grid)


def test_arithmetic_precedence():
    fn = compile_expression("1+2*3")
    assert fn({}) == 7


def test_parentheses_override_precedence():
    fn = compile_expression("(1+2)*3")
    assert fn({}) == 9


def test_comparison_and_boolean_ops():
    fn = compile_expression("if(n>=2 and n<=3, 1, 0)")
    assert fn({"n": 2}) == 1
    assert fn({"n": 3}) == 1
    assert fn({"n": 4}) == 0


def test_min_max_floor_abs():
    assert compile_expression("min(3, 7)")({}) == 3
    assert compile_expression("max(3, 7)")({}) == 7
    assert compile_expression("floor(3.9)")({}) == 3
    assert compile_expression("abs(0-5)")({}) == 5


def test_random_function_is_seeded():
    m = expr_model("if(r() < 0.5, 1, 0)")
    a = Simulation(m, shape=(16, 16), seed=99, initialize=False)
    b = Simulation(m, shape=(16, 16), seed=99, initialize=False)
    a.initialize({"type": "uniform", "value": 1})
    b.initialize({"type": "uniform", "value": 1})
    a.step()
    b.step()
    assert np.array_equal(a.grid, b.grid)
    assert 0 < int(a.grid.sum()) < 256


def test_division_by_zero_does_not_crash():
    fn = compile_expression("if(n==0, 0, s/n)")
    assert fn({"n": 0, "s": 1}) == 0


def test_modulo_by_zero_is_zero_in_both_stepping_paths():
    assert compile_expression("5 % 0")({}) == 0
    assert compile_expression("(0-5) % 3")({}) == 1  # floored semantics
    for update in ("synchronous", "sequential"):
        sim = Simulation(
            expr_model("5 % 0", update=update), shape=(3, 3), initialize=False
        )
        sim.step()
        assert np.all(sim.grid == 0)


def test_syntax_error_raises_spec_error():
    with pytest.raises(SpecError):
        compile_expression("if(n==3,")


@pytest.mark.parametrize(
    "src",
    ["(" * 500 + "1" + ")" * 500, "not " * 500 + "s", "-" * 500 + "s"],
)
def test_deeply_nested_expression_raises_spec_error_not_recursion(src):
    with pytest.raises(SpecError) as ei:
        compile_expression(src)
    assert ei.value.code == "bad_expression"
    assert "nested too deeply" in ei.value.message


def test_nesting_below_limit_still_parses():
    depth = 90
    src = "(" * depth + "1+2" + ")" * depth
    assert compile_expression(src)({}) == 3


def test_nesting_at_limit_still_parses():
    # MAX_DEPTH parens: the check is `depth > MAX_DEPTH`, so exactly at the
    # cap must still parse.
    src = "(" * MAX_DEPTH + "1+2" + ")" * MAX_DEPTH
    assert compile_expression(src)({}) == 3


def test_nesting_one_over_limit_raises():
    depth = MAX_DEPTH + 1
    with pytest.raises(SpecError) as ei:
        compile_expression("(" * depth + "1" + ")" * depth)
    assert ei.value.code == "bad_expression"
    assert "nested too deeply" in ei.value.message


def test_unknown_function_raises():
    with pytest.raises(SpecError):
        compile_expression("bogus(1)")


def test_unknown_variable_raises():
    with pytest.raises(SpecError):
        compile_expression("qq + 1")


# --- coordinate bindings (regression: 3D y/z were both mapped to axis 0) -----


def coord_model(source: str, dimensions: int, update: str = "synchronous"):
    return {
        "id": "coords",
        "name": "Coordinate Probe",
        "dimensions": dimensions,
        "states": 2,
        "neighborhood": {"type": "moore", "radius": 1},
        "boundary": "dead",
        "background": 0,
        "update": update,
        "rule": {"type": "expression", "source": source},
    }


@pytest.mark.parametrize("update", ["synchronous", "sequential"])
def test_expression_coordinates_3d_y_is_middle_axis(update):
    """x=last axis, y=middle, z=first; see SEMANTICS 5.11."""
    sim = Simulation(
        coord_model("if(y == 0 and x == 0, 1, 0)", 3, update),
        shape=(2, 2, 4),
        initialize=False,
    )
    sim.step()
    g = sim.grid
    assert g[0, 0, 0] == 1
    assert g[1, 0, 0] == 1, "depth (z) must not influence the y/x condition"
    assert g[0, 1, 0] == 0, "y == 1 must not satisfy y == 0"
    assert g[0, 0, 1] == 0, "x == 1 must not satisfy x == 0"


@pytest.mark.parametrize("update", ["synchronous", "sequential"])
def test_expression_coordinates_3d_all_three_axes(update):
    sim = Simulation(
        coord_model("if(z == 1 and y == 1 and x == 3, 1, 0)", 3, update),
        shape=(2, 2, 4),
        initialize=False,
    )
    sim.step()
    assert sim.grid[1, 1, 3] == 1
    assert int(sim.grid.sum()) == 1


def test_expression_coordinates_2d():
    sim = Simulation(coord_model("if(y == 2 and x == 3, 1, 0)", 2), shape=(4, 5))
    sim.step()
    assert sim.grid[2, 3] == 1
    assert int(sim.grid.sum()) == 1


def test_expression_coordinates_1d():
    sim = Simulation(coord_model("if(y == 0, 1, 0)", 1), shape=(6,))
    sim.step()
    assert int(sim.grid.sum()) == 6, "y is always 0 in 1D"

    sim2 = Simulation(coord_model("if(x == 2, 1, 0)", 1), shape=(6,))
    sim2.step()
    assert sim2.grid.tolist() == [0, 0, 1, 0, 0, 0]


# ------------------------------------------------------- parser error edges
def test_trailing_whitespace_is_ignored():
    assert compile_expression("1 + 2   ")({}) == 3
    assert compile_expression("   s + 1\t")({"s": 4}) == 5


def test_unexpected_character_raises_bad_expression():
    with pytest.raises(SpecError) as ei:
        compile_expression("1 $ 2")
    assert ei.value.code == "bad_expression"
    assert "unexpected character" in ei.value.message


def test_unclosed_paren_raises_bad_expression():
    with pytest.raises(SpecError) as ei:
        compile_expression("(1 + 2")
    assert ei.value.code == "bad_expression"
    assert "expected" in ei.value.message


def test_trailing_token_raises_bad_expression():
    with pytest.raises(SpecError) as ei:
        compile_expression("1 2")
    assert ei.value.code == "bad_expression"
    assert "unexpected trailing token" in ei.value.message


def test_unary_plus_is_a_noop():
    assert compile_expression("+s")({"s": 5}) == 5
    assert compile_expression("++s")({"s": 5}) == 5


def test_keyword_in_primary_position_raises_bad_expression():
    with pytest.raises(SpecError) as ei:
        compile_expression("and")
    assert ei.value.code == "bad_expression"
    assert "unexpected keyword" in ei.value.message


def test_r_call_with_arguments_rejected():
    with pytest.raises(SpecError) as ei:
        compile_expression("r(1)")
    assert ei.value.code == "bad_expression"
    assert "r() takes no arguments" in ei.value.message


@pytest.mark.parametrize(
    "src,arity",
    [("min(1)", 2), ("floor(1, 2)", 1), ("if(1, 2)", 3)],
)
def test_function_arity_enforced(src, arity):
    with pytest.raises(SpecError) as ei:
        compile_expression(src)
    assert ei.value.code == "bad_expression"
    assert f"expects {arity} arguments" in ei.value.message
