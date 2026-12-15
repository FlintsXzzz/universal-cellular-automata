"""Restricted expression language for user-defined rules (docs/SEMANTICS.md 5.11).

The same grammar is reimplemented in TypeScript; both must accept exactly the
same programs. Parsing happens once at model load, so an invalid expression is
a load-time error rather than a mid-run crash.
"""

from __future__ import annotations

import math
import re
from typing import Any, Callable

import numpy as np

from ..core.grid import SpecError

_TOKEN_RE = re.compile(
    r"\s*(?:(?P<num>\d+(?:\.\d+)?(?:[eE][+-]?\d+)?)|(?P<id>[A-Za-z_][A-Za-z0-9_]*)|(?P<op><=|>=|==|!=|[-+*/%(),<>]))"
)

KEYWORDS = {"and", "or", "not"}
CONSTANTS = {"pi": math.pi, "e": math.e}
# Nesting limit for the recursive-descent parser. The TypeScript parser must
# use the same cap (web/src/simulation/expression.ts) for parity.
MAX_DEPTH = 100


def _tokenize(src: str) -> list[tuple[str, str]]:
    pos = 0
    out: list[tuple[str, str]] = []
    while pos < len(src):
        m = _TOKEN_RE.match(src, pos)
        if not m:
            if src[pos:].strip() == "":
                break
            raise SpecError(
                "bad_expression",
                f"unexpected character {src[pos]!r} at {pos}",
                "rule.source",
            )
        pos = m.end()
        if m.group("num") is not None:
            out.append(("num", m.group("num")))
        elif m.group("id") is not None:
            out.append(("id", m.group("id")))
        else:
            out.append(("op", m.group("op")))
    out.append(("eof", ""))
    return out


class _Parser:
    def __init__(self, tokens: list[tuple[str, str]], src: str) -> None:
        self.t = tokens
        self.i = 0
        self.src = src
        self.depth = 0

    def _descend(self) -> None:
        self.depth += 1
        if self.depth > MAX_DEPTH:
            raise SpecError(
                "bad_expression",
                f"expression nested too deeply (limit {MAX_DEPTH})",
                "rule.source",
            )

    def _ascend(self) -> None:
        self.depth -= 1

    def peek(self) -> tuple[str, str]:
        return self.t[self.i]

    def take(self) -> tuple[str, str]:
        tok = self.t[self.i]
        self.i += 1
        return tok

    def expect(self, op: str) -> None:
        kind, val = self.take()
        if kind != "op" or val != op:
            raise SpecError(
                "bad_expression", f"expected {op!r} but found {val!r}", "rule.source"
            )

    def parse(self):
        node = self.parse_or()
        kind, val = self.peek()
        if kind != "eof":
            raise SpecError(
                "bad_expression", f"unexpected trailing token {val!r}", "rule.source"
            )
        return node

    def parse_or(self):
        node = self.parse_and()
        while self.peek() == ("id", "or"):
            self.take()
            node = ("bin", "or", node, self.parse_and())
        return node

    def parse_and(self):
        node = self.parse_not()
        while self.peek() == ("id", "and"):
            self.take()
            node = ("bin", "and", node, self.parse_not())
        return node

    def parse_not(self):
        if self.peek() == ("id", "not"):
            self.take()
            self._descend()
            node = ("un", "not", self.parse_not())
            self._ascend()
            return node
        return self.parse_cmp()

    def parse_cmp(self):
        node = self.parse_add()
        kind, val = self.peek()
        if kind == "op" and val in ("<", ">", "<=", ">=", "==", "!="):
            self.take()
            node = ("bin", val, node, self.parse_add())
        return node

    def parse_add(self):
        node = self.parse_mul()
        while self.peek()[0] == "op" and self.peek()[1] in ("+", "-"):
            op = self.take()[1]
            node = ("bin", op, node, self.parse_mul())
        return node

    def parse_mul(self):
        node = self.parse_unary()
        while self.peek()[0] == "op" and self.peek()[1] in ("*", "/", "%"):
            op = self.take()[1]
            node = ("bin", op, node, self.parse_unary())
        return node

    def parse_unary(self):
        if self.peek() == ("op", "-"):
            self.take()
            self._descend()
            node = ("un", "neg", self.parse_unary())
            self._ascend()
            return node
        if self.peek() == ("op", "+"):
            self.take()
            self._descend()
            node = self.parse_unary()
            self._ascend()
            return node
        return self.parse_primary()

    def parse_primary(self):
        kind, val = self.take()
        if kind == "num":
            return ("num", float(val))
        if kind == "id":
            if val in KEYWORDS:
                raise SpecError(
                    "bad_expression", f"unexpected keyword {val!r}", "rule.source"
                )
            if self.peek() == ("op", "("):
                self.take()
                args = []
                if self.peek() != ("op", ")"):
                    self._descend()
                    args.append(self.parse_or())
                    self._ascend()
                    while self.peek() == ("op", ","):
                        self.take()
                        self._descend()
                        args.append(self.parse_or())
                        self._ascend()
                self.expect(")")
                return ("call", val, args)
            return ("var", val)
        if kind == "op" and val == "(":
            self._descend()
            node = self.parse_or()
            self._ascend()
            self.expect(")")
            return node
        raise SpecError("bad_expression", f"unexpected token {val!r}", "rule.source")


_ALLOWED_VARS = {"s", "n", "t", "x", "y", "z", "g"}
_FUNCS: dict[str, tuple[int, Callable]] = {
    "if": (3, lambda c, a, b: np.where(c, a, b)),
    "min": (2, lambda a, b: np.minimum(a, b)),
    "max": (2, lambda a, b: np.maximum(a, b)),
    "floor": (1, lambda a: np.floor(a)),
    "abs": (1, lambda a: np.abs(a)),
}


def _compile_node(node) -> Callable[[dict], Any]:
    tag = node[0]
    if tag == "num":
        v = node[1]
        return lambda env: v
    if tag == "var":
        name = node[1]
        if name == "r":
            return lambda env: env["r"]
        if name in CONSTANTS:
            v = CONSTANTS[name]
            return lambda env: v
        if name not in _ALLOWED_VARS:
            raise SpecError(
                "bad_expression", f"unknown variable {name!r}", "rule.source"
            )
        return lambda env: env[name]
    if tag == "un":
        op = node[1]
        inner = _compile_node(node[2])
        if op == "neg":
            return lambda env: -inner(env)
        return lambda env: np.logical_not(inner(env))
    if tag == "bin":
        op = node[1]
        left = _compile_node(node[2])
        right = _compile_node(node[3])
        if op == "+":
            return lambda env: left(env) + right(env)
        if op == "-":
            return lambda env: left(env) - right(env)
        if op == "*":
            return lambda env: left(env) * right(env)
        if op == "/":

            def _div(env):
                num = left(env)
                den = np.asarray(right(env))
                # Division by zero yields 0 rather than inf/NaN, and the `out`
                # buffer keeps every slot initialised (no garbage memory).
                return np.divide(
                    num,
                    den,
                    out=np.zeros(
                        np.broadcast(num, den).shape,
                        dtype=np.result_type(num, den, np.float64),
                    ),
                    where=den != 0,
                )

            return _div
        if op == "%":

            def _mod(env):
                num = left(env)
                den = np.asarray(right(env))
                # As with `/`, a zero divisor yields 0 rather than NaN. np.mod
                # keeps floored semantics (result sign follows the divisor).
                return np.mod(
                    num,
                    den,
                    out=np.zeros(
                        np.broadcast(num, den).shape,
                        dtype=np.result_type(num, den, np.float64),
                    ),
                    where=den != 0,
                )

            return _mod
        if op == "<":
            return lambda env: left(env) < right(env)
        if op == ">":
            return lambda env: left(env) > right(env)
        if op == "<=":
            return lambda env: left(env) <= right(env)
        if op == ">=":
            return lambda env: left(env) >= right(env)
        if op == "==":
            return lambda env: left(env) == right(env)
        if op == "!=":
            return lambda env: left(env) != right(env)
        if op == "and":
            return lambda env: np.logical_and(left(env), right(env))
        if op == "or":
            return lambda env: np.logical_or(left(env), right(env))
        raise SpecError("bad_expression", f"unsupported operator {op!r}", "rule.source")
    if tag == "call":
        name = node[1]
        if name == "r":
            if node[2]:
                raise SpecError(
                    "bad_expression", "r() takes no arguments", "rule.source"
                )
            return lambda env: env["r"]
        if name not in _FUNCS:
            raise SpecError(
                "bad_expression", f"unknown function {name!r}", "rule.source"
            )
        arity, fn = _FUNCS[name]
        if len(node[2]) != arity:
            raise SpecError(
                "bad_expression", f"{name} expects {arity} arguments", "rule.source"
            )
        args = [_compile_node(a) for a in node[2]]
        return lambda env: fn(*[a(env) for a in args])
    raise SpecError("bad_expression", "invalid expression tree", "rule.source")


def _parse(src: str):
    tokens = _tokenize(src)
    try:
        return _Parser(tokens, src).parse()
    except RecursionError as exc:  # backstop: never leak a stack overflow
        raise SpecError(
            "bad_expression", "expression nested too deeply", "rule.source"
        ) from exc


def compile_expression(src: str) -> Callable[[dict], Any]:
    return _compile_node(_parse(src))


def ast_to_dict(node) -> dict:
    """Serialise the parsed tree (used by tests to prove parser parity)."""
    tag = node[0]
    if tag == "num":
        return {"t": "num", "v": node[1]}
    if tag == "var":
        return {"t": "var", "v": node[1]}
    if tag == "un":
        return {"t": "un", "op": node[1], "a": ast_to_dict(node[2])}
    if tag == "bin":
        return {
            "t": "bin",
            "op": node[1],
            "a": ast_to_dict(node[2]),
            "b": ast_to_dict(node[3]),
        }
    return {"t": "call", "f": node[1], "args": [ast_to_dict(a) for a in node[2]]}


def parse_ast(src: str) -> dict:
    return ast_to_dict(_parse(src))
