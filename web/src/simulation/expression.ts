import { SpecError } from "./errors";

export interface ExpressionEnv {
  s: number;
  n: number;
  t: number;
  x: number;
  y: number;
  z: number;
  g: number;
  r: number;
  pi: number;
  e: number;
}

type ExprNode =
  | { tag: "num"; v: number }
  | { tag: "var"; v: string }
  | { tag: "un"; op: "neg" | "not"; a: ExprNode }
  | { tag: "bin"; op: string; a: ExprNode; b: ExprNode }
  | { tag: "call"; f: string; args: ExprNode[] };

type EvalFn = (env: ExpressionEnv) => number;

const KEYWORDS = new Set(["and", "or", "not"]);
const CONSTANTS: Record<string, number> = { pi: Math.PI, e: Math.E };
const ALLOWED_VARS = new Set(["s", "n", "t", "x", "y", "z", "g"]);
// Nesting limit for the recursive-descent parser. The Python parser must use
// the same cap (python/uca_engine/rules/expression.py) for parity.
const MAX_DEPTH = 100;

interface FuncDef {
  arity: number;
  apply: (args: number[]) => number;
}

const FUNCTIONS: Record<string, FuncDef> = {
  if: {
    arity: 3,
    // Match Python/reference truthiness: NaN is truthy (non-zero), unlike JS
    // where `NaN` is falsy. `toBool` uses `toNum(v) !== 0`, so NaN passes.
    apply: (args) => (toBool(args[0]) ? args[1] : args[2]),
  },
  min: { arity: 2, apply: (args) => Math.min(args[0], args[1]) },
  max: { arity: 2, apply: (args) => Math.max(args[0], args[1]) },
  floor: { arity: 1, apply: (args) => Math.floor(args[0]) },
  abs: { arity: 1, apply: (args) => Math.abs(args[0]) },
};

function toNum(v: number | boolean): number {
  return typeof v === "boolean" ? (v ? 1 : 0) : v;
}

function toBool(v: number | boolean): boolean {
  return typeof v === "boolean" ? v : toNum(v) !== 0;
}

const TOKEN_RE =
  /\s*(?:(\d+(?:\.\d+)?(?:[eE][+-]?\d+)?)|([A-Za-z_][A-Za-z0-9_]*)|(<=|>=|==|!=|[-+*/%(),<>]))/y;

interface Token {
  type: "num" | "id" | "op" | "eof";
  value: string;
}

function tokenize(src: string): Token[] {
  const tokens: Token[] = [];
  let pos = 0;
  while (pos < src.length) {
    TOKEN_RE.lastIndex = pos;
    const m = TOKEN_RE.exec(src);
    if (m === null) {
      if (src.slice(pos).trim() === "") break;
      throw new SpecError(
        "bad_expression",
        `unexpected character '${src[pos]}' at ${pos}`,
        "rule.source",
      );
    }
    pos = TOKEN_RE.lastIndex;
    if (m[1] !== undefined) tokens.push({ type: "num", value: m[1] });
    else if (m[2] !== undefined) tokens.push({ type: "id", value: m[2] });
    else tokens.push({ type: "op", value: m[3] });
  }
  tokens.push({ type: "eof", value: "" });
  return tokens;
}

class Parser {
  private i = 0;
  private depth = 0;

  constructor(private readonly tokens: Token[]) {}

  private descend(): void {
    this.depth += 1;
    if (this.depth > MAX_DEPTH) {
      throw new SpecError(
        "bad_expression",
        `expression nested too deeply (limit ${MAX_DEPTH})`,
        "rule.source",
      );
    }
  }

  private ascend(): void {
    this.depth -= 1;
  }

  private peek(): Token {
    return this.tokens[this.i];
  }

  private take(): Token {
    const t = this.tokens[this.i];
    this.i += 1;
    return t;
  }

  private expectOp(op: string): void {
    const t = this.take();
    if (t.type !== "op" || t.value !== op) {
      throw new SpecError(
        "bad_expression",
        `expected '${op}' but found '${t.value}'`,
        "rule.source",
      );
    }
  }

  parse(): ExprNode {
    const node = this.parseOr();
    const t = this.peek();
    if (t.type !== "eof") {
      throw new SpecError(
        "bad_expression",
        `unexpected trailing token '${t.value}'`,
        "rule.source",
      );
    }
    return node;
  }

  private parseOr(): ExprNode {
    let node = this.parseAnd();
    while (this.peek().type === "id" && this.peek().value === "or") {
      this.take();
      node = { tag: "bin", op: "or", a: node, b: this.parseAnd() };
    }
    return node;
  }

  private parseAnd(): ExprNode {
    let node = this.parseNot();
    while (this.peek().type === "id" && this.peek().value === "and") {
      this.take();
      node = { tag: "bin", op: "and", a: node, b: this.parseNot() };
    }
    return node;
  }

  private parseNot(): ExprNode {
    const t = this.peek();
    if (t.type === "id" && t.value === "not") {
      this.take();
      this.descend();
      const node = { tag: "un" as const, op: "not" as const, a: this.parseNot() };
      this.ascend();
      return node;
    }
    return this.parseCmp();
  }

  private parseCmp(): ExprNode {
    const node = this.parseAdd();
    const t = this.peek();
    if (
      t.type === "op" &&
      (t.value === "<" || t.value === ">" || t.value === "<=" || t.value === ">=" || t.value === "==" || t.value === "!=")
    ) {
      this.take();
      const rhs = this.parseAdd();
      return { tag: "bin", op: t.value, a: node, b: rhs };
    }
    return node;
  }

  private parseAdd(): ExprNode {
    let node = this.parseMul();
    for (;;) {
      const t = this.peek();
      if (t.type === "op" && (t.value === "+" || t.value === "-")) {
        this.take();
        node = { tag: "bin", op: t.value, a: node, b: this.parseMul() };
      } else {
        return node;
      }
    }
  }

  private parseMul(): ExprNode {
    let node = this.parseUnary();
    for (;;) {
      const t = this.peek();
      if (t.type === "op" && (t.value === "*" || t.value === "/" || t.value === "%")) {
        this.take();
        node = { tag: "bin", op: t.value, a: node, b: this.parseUnary() };
      } else {
        return node;
      }
    }
  }

  private parseUnary(): ExprNode {
    const t = this.peek();
    if (t.type === "op" && t.value === "-") {
      this.take();
      this.descend();
      const node = { tag: "un" as const, op: "neg" as const, a: this.parseUnary() };
      this.ascend();
      return node;
    }
    if (t.type === "op" && t.value === "+") {
      this.take();
      this.descend();
      const node = this.parseUnary();
      this.ascend();
      return node;
    }
    return this.parsePrimary();
  }

  private parsePrimary(): ExprNode {
    const t = this.take();
    if (t.type === "num") {
      return { tag: "num", v: Number(t.value) };
    }
    if (t.type === "id") {
      if (KEYWORDS.has(t.value)) {
        throw new SpecError(
          "bad_expression",
          `unexpected keyword '${t.value}'`,
          "rule.source",
        );
      }
      const next = this.peek();
      if (next.type === "op" && next.value === "(") {
        this.take();
        const args: ExprNode[] = [];
        if (!(this.peek().type === "op" && this.peek().value === ")")) {
          this.descend();
          args.push(this.parseOr());
          this.ascend();
          while (this.peek().type === "op" && this.peek().value === ",") {
            this.take();
            this.descend();
            args.push(this.parseOr());
            this.ascend();
          }
        }
        this.expectOp(")");
        return { tag: "call", f: t.value, args };
      }
      return { tag: "var", v: t.value };
    }
    if (t.type === "op" && t.value === "(") {
      this.descend();
      const node = this.parseOr();
      this.ascend();
      this.expectOp(")");
      return node;
    }
    throw new SpecError(
      "bad_expression",
      `unexpected token '${t.value}'`,
      "rule.source",
    );
  }
}

function compileNode(node: ExprNode): EvalFn {
  switch (node.tag) {
    case "num": {
      const v = node.v;
      return () => v;
    }
    case "var": {
      const name = node.v;
      if (name === "r") {
        return (env) => env.r;
      }
      if (name in CONSTANTS) {
        const v = CONSTANTS[name];
        return () => v;
      }
      if (!ALLOWED_VARS.has(name)) {
        throw new SpecError(
          "bad_expression",
          `unknown variable '${name}'`,
          "rule.source",
        );
      }
      const key = name as keyof ExpressionEnv;
      return (env) => env[key];
    }
    case "un": {
      const inner = compileNode(node.a);
      if (node.op === "neg") {
        return (env) => -toNum(inner(env));
      }
      return (env) => (toBool(inner(env)) ? 0 : 1);
    }
    case "bin": {
      const op = node.op;
      const left = compileNode(node.a);
      const right = compileNode(node.b);
      switch (op) {
        case "+":
          return (env) => toNum(left(env)) + toNum(right(env));
        case "-":
          return (env) => toNum(left(env)) - toNum(right(env));
        case "*":
          return (env) => toNum(left(env)) * toNum(right(env));
        case "/":
          return (env) => {
            const num = toNum(left(env));
            const den = toNum(right(env));
            if (den === 0) return 0;
            return num / den;
          };
        case "%":
          return (env) => {
            const num = toNum(left(env));
            const den = toNum(right(env));
            if (den === 0) return 0;
            // Floored modulo, matching Python/NumPy and `reference_impl`:
            // result has the sign of `den` (or zero), e.g. -2 % -3 === -2.
            return num - Math.floor(num / den) * den;
          };
        case "<":
          return (env) => (toNum(left(env)) < toNum(right(env)) ? 1 : 0);
        case ">":
          return (env) => (toNum(left(env)) > toNum(right(env)) ? 1 : 0);
        case "<=":
          return (env) => (toNum(left(env)) <= toNum(right(env)) ? 1 : 0);
        case ">=":
          return (env) => (toNum(left(env)) >= toNum(right(env)) ? 1 : 0);
        case "==":
          return (env) => (toNum(left(env)) === toNum(right(env)) ? 1 : 0);
        case "!=":
          return (env) => (toNum(left(env)) !== toNum(right(env)) ? 1 : 0);
        case "and":
          return (env) => {
            const a = toBool(left(env));
            const b = toBool(right(env));
            return a && b ? 1 : 0;
          };
        case "or":
          return (env) => {
            const a = toBool(left(env));
            const b = toBool(right(env));
            return a || b ? 1 : 0;
          };
        default:
          throw new SpecError(
            "bad_expression",
            `unsupported operator '${op}'`,
            "rule.source",
          );
      }
    }
    case "call": {
      const fn = node.f;
      if (fn === "r") {
        if (node.args.length !== 0) {
          throw new SpecError(
            "bad_expression",
            "r() takes no arguments",
            "rule.source",
          );
        }
        return (env) => env.r;
      }
      const def = FUNCTIONS[fn];
      if (def === undefined) {
        throw new SpecError(
          "bad_expression",
          `unknown function '${fn}'`,
          "rule.source",
        );
      }
      if (node.args.length !== def.arity) {
        throw new SpecError(
          "bad_expression",
          `${fn} expects ${def.arity} arguments`,
          "rule.source",
        );
      }
      const subs = node.args.map((a) => compileNode(a));
      return (env) => {
        const args = subs.map((f) => toNum(f(env)));
        return def.apply(args);
      };
    }
  }
}

export function compileExpression(src: string): EvalFn {
  const tokens = tokenize(src);
  let tree: ExprNode;
  try {
    tree = new Parser(tokens).parse();
  } catch (err) {
    // Backstop: never leak a stack overflow to the caller.
    if (err instanceof RangeError) {
      throw new SpecError(
        "bad_expression",
        "expression nested too deeply",
        "rule.source",
      );
    }
    throw err;
  }
  return compileNode(tree);
}
