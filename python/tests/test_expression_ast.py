"""parse_ast serialisation: the parser-parity view shared with the web engine."""

from uca_engine.rules.expression import parse_ast


def test_parse_ast_number_and_variable():
    assert parse_ast("42") == {"t": "num", "v": 42.0}
    assert parse_ast("x") == {"t": "var", "v": "x"}


def test_parse_ast_unary_negation():
    assert parse_ast("-x") == {
        "t": "un",
        "op": "neg",
        "a": {"t": "var", "v": "x"},
    }


def test_parse_ast_binary_precedence():
    assert parse_ast("1 + 2 * 3") == {
        "t": "bin",
        "op": "+",
        "a": {"t": "num", "v": 1.0},
        "b": {
            "t": "bin",
            "op": "*",
            "a": {"t": "num", "v": 2.0},
            "b": {"t": "num", "v": 3.0},
        },
    }


def test_parse_ast_call_with_multiple_arguments():
    assert parse_ast("max(x, 1)") == {
        "t": "call",
        "f": "max",
        "args": [{"t": "var", "v": "x"}, {"t": "num", "v": 1.0}],
    }


def test_parse_ast_parentheses_override_precedence():
    tree = parse_ast("(1 + 2) * 3")
    assert tree["t"] == "bin"
    assert tree["op"] == "*"
    assert tree["a"] == {
        "t": "bin",
        "op": "+",
        "a": {"t": "num", "v": 1.0},
        "b": {"t": "num", "v": 2.0},
    }
