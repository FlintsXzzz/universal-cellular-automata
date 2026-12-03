"""Independent scalar evaluator for the UCA expression language.

This module is intentionally separate from ``uca_engine.rules.expression`` and
from the TypeScript evaluator: it has its own tokenizer, recursive-descent
parser and tree-walking evaluator. It is scalar by design, because the naive
reference implementation evaluates one cell at a time.

It is *not* a fast implementation. Its only job is to provide an independent,
auditable oracle for ``docs/SEMANTICS.md`` section 5.11.

Semantics implemented here (verified against the contract and both engines):

* values are numbers; booleans are represented as 0/1
* every operand and every function argument is evaluated eagerly
* division by zero yields 0; modulo by zero yields 0
* ``%`` follows the divisor's sign (Python/NumPy ``mod``)
* ``if(cond, a, b)`` evaluates all three arguments, then selects
* ``r`` / ``r()`` reads the single random value supplied for this cell
* unknown identifiers, functions, arity errors, trailing tokens and bad
  characters raise :class:`ReferenceExpressionError`
"""

from __future__ import annotations

import math

__all__ = [
    "CONSTANTS",
    "VARIABLES",
    "ReferenceExpressionError",
    "compile_expression",
    "evaluate",
]

CONSTANTS = {"pi": math.pi, "e": math.e}
VARIABLES = {"s", "n", "t", "x", "y", "z", "g"}
_FUNCTIONS = {"if": 3, "min": 2, "max": 2, "floor": 1, "abs": 1}
_COMPARISONS = {"<", ">", "<=", ">=", "==", "!="}


class ReferenceExpressionError(ValueError):
    """Raised for malformed or unsupported expressions."""


def tokenize(source: str) -> list[tuple[str, object]]:
    tokens: list[tuple[str, object]] = []
    i = 0
    n = len(source)
    while i < n:
        ch = source[i]
        if ch.isspace():
            i += 1
            continue
        if ch.isdigit() or (ch == "." and i + 1 < n and source[i + 1].isdigit()):
            start = i
            while i < n and source[i].isdigit():
                i += 1
            if i < n and source[i] == ".":
                i += 1
                while i < n and source[i].isdigit():
                    i += 1
            if i < n and source[i] in "eE":
                j = i + 1
                if j < n and source[j] in "+-":
                    j += 1
                if j >= n or not source[j].isdigit():
                    raise ReferenceExpressionError(
                        f"malformed exponent in number {source[start : i + 1]!r}"
                    )
                i = j
                while i < n and source[i].isdigit():
                    i += 1
            tokens.append(("num", float(source[start:i])))
            continue
        if ch.isalpha() or ch == "_":
            start = i
            i += 1
            while i < n and (source[i].isalnum() or source[i] == "_"):
                i += 1
            tokens.append(("id", source[start:i]))
            continue
        two = source[i : i + 2]
        if two in ("<=", ">=", "==", "!="):
            tokens.append(("op", two))
            i += 2
            continue
        if ch in "+-*/%(),<>":
            tokens.append(("op", ch))
            i += 1
            continue
        raise ReferenceExpressionError(f"unexpected character {ch!r}")
    tokens.append(("eof", ""))
    return tokens


class _Parser:
    def __init__(self, tokens: list[tuple[str, object]]) -> None:
        self.tokens = tokens
        self.pos = 0

    def peek(self) -> tuple[str, object]:
        return self.tokens[self.pos]

    def take(self) -> tuple[str, object]:
        tok = self.tokens[self.pos]
        self.pos += 1
        return tok

    def expect(self, kind: str, value: object) -> None:
        tok = self.peek()
        if tok != (kind, value):
            raise ReferenceExpressionError(f"expected {value!r}, got {tok[1]!r}")
        self.take()

    def parse(self):
        node = self.parse_or()
        if self.peek()[0] != "eof":
            raise ReferenceExpressionError(f"trailing token {self.peek()[1]!r}")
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
            return ("un", "not", self.parse_not())
        return self.parse_comparison()

    def parse_comparison(self):
        node = self.parse_add()
        tok = self.peek()
        if tok[0] == "op" and tok[1] in _COMPARISONS:
            self.take()
            node = ("bin", tok[1], node, self.parse_add())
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
        tok = self.peek()
        if tok == ("op", "-"):
            self.take()
            return ("un", "neg", self.parse_unary())
        if tok == ("op", "+"):
            self.take()
            return self.parse_unary()
        return self.parse_primary()

    def parse_primary(self):
        kind, value = self.peek()
        if kind == "num":
            self.take()
            return ("num", value)
        if kind == "id":
            self.take()
            if self.peek() == ("op", "("):
                self.take()
                args = []
                if self.peek() != ("op", ")"):
                    args.append(self.parse_or())
                    while self.peek() == ("op", ","):
                        self.take()
                        args.append(self.parse_or())
                self.expect("op", ")")
                return ("call", value, args)
            return ("var", value)
        if kind == "op" and value == "(":
            self.take()
            node = self.parse_or()
            self.expect("op", ")")
            return node
        raise ReferenceExpressionError(f"unexpected token {value!r}")


def compile_expression(source: str):
    """Parse ``source`` into an independent AST."""
    return _Parser(tokenize(source)).parse()


def _truth(value: float) -> bool:
    return value != 0


def evaluate(node, env: dict[str, float]) -> float:
    tag = node[0]
    if tag == "num":
        return float(node[1])
    if tag == "var":
        name = node[1]
        if name == "r":
            return float(env["r"])
        if name in CONSTANTS:
            return float(CONSTANTS[name])
        if name in VARIABLES:
            return float(env[name])
        raise ReferenceExpressionError(f"unknown variable {name!r}")
    if tag == "un":
        op = node[1]
        value = evaluate(node[2], env)
        if op == "neg":
            return -value
        return 0.0 if _truth(value) else 1.0
    if tag == "bin":
        op = node[1]
        left = evaluate(node[2], env)
        right = evaluate(node[3], env)
        if op == "+":
            return left + right
        if op == "-":
            return left - right
        if op == "*":
            return left * right
        if op == "/":
            return 0.0 if right == 0 else left / right
        if op == "%":
            return 0.0 if right == 0 else left % right
        if op == "<":
            return 1.0 if left < right else 0.0
        if op == ">":
            return 1.0 if left > right else 0.0
        if op == "<=":
            return 1.0 if left <= right else 0.0
        if op == ">=":
            return 1.0 if left >= right else 0.0
        if op == "==":
            return 1.0 if left == right else 0.0
        if op == "!=":
            return 1.0 if left != right else 0.0
        if op == "and":
            return 1.0 if (_truth(left) and _truth(right)) else 0.0
        if op == "or":
            return 1.0 if (_truth(left) or _truth(right)) else 0.0
        raise ReferenceExpressionError(f"unsupported operator {op!r}")
    if tag == "call":
        name = node[1]
        if name == "r":
            if node[2]:
                raise ReferenceExpressionError("r() takes no arguments")
            return float(env["r"])
        arity = _FUNCTIONS.get(name)
        if arity is None:
            raise ReferenceExpressionError(f"unknown function {name!r}")
        if len(node[2]) != arity:
            raise ReferenceExpressionError(
                f"{name} expects {arity} arguments, got {len(node[2])}"
            )
        args = [evaluate(arg, env) for arg in node[2]]
        if name == "if":
            return args[1] if _truth(args[0]) else args[2]
        if name == "min":
            return min(args[0], args[1])
        if name == "max":
            return max(args[0], args[1])
        if name == "floor":
            return float(math.floor(args[0]))
        if name == "abs":
            return abs(args[0])
        raise ReferenceExpressionError(f"unsupported function {name!r}")
    raise ReferenceExpressionError(f"unknown node {tag!r}")
