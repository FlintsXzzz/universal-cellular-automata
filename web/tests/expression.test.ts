import { describe, expect, it } from "vitest";
import { compileExpression } from "../src/simulation/expression";
import type { ExpressionEnv } from "../src/simulation/expression";
import { SpecError } from "../src/simulation/errors";

function env(overrides: Partial<ExpressionEnv> = {}): ExpressionEnv {
  return {
    s: 0,
    n: 0,
    t: 0,
    x: 0,
    y: 0,
    z: 0,
    g: 0,
    r: 0,
    pi: Math.PI,
    e: Math.E,
    ...overrides,
  };
}

describe("Expression parser/evaluator (docs/SEMANTICS.md section 5.11)", () => {
  it("evaluates arithmetic with correct precedence", () => {
    expect(compileExpression("1+2*3")(env())).toBe(7);
    expect(compileExpression("(1+2)*3")(env())).toBe(9);
  });

  it("evaluates comparisons and boolean ops", () => {
    const fn = compileExpression("if(n>=2 and n<=3, 1, 0)");
    expect(fn(env({ n: 2 }))).toBe(1);
    expect(fn(env({ n: 3 }))).toBe(1);
    expect(fn(env({ n: 4 }))).toBe(0);
  });

  it("evaluates min/max/floor/abs", () => {
    expect(compileExpression("min(3, 7)")(env())).toBe(3);
    expect(compileExpression("max(3, 7)")(env())).toBe(7);
    expect(compileExpression("floor(3.9)")(env())).toBe(3);
    expect(compileExpression("abs(0-5)")(env())).toBe(5);
  });

  it("division by zero yields 0", () => {
    const fn = compileExpression("if(n==0, 0, s/n)");
    expect(fn(env({ n: 0, s: 1 }))).toBe(0);
  });

  it("if() uses numeric truthiness, so NaN is true", () => {
    const fn = compileExpression("if(s, 1, 0)");
    // Python/NumPy np.where treats NaN as truthy; JS `NaN ? ...` would not.
    expect(fn(env({ s: NaN }))).toBe(1);
    expect(fn(env({ s: 0 }))).toBe(0);
    expect(fn(env({ s: -2 }))).toBe(1);
  });

  it("throws SpecError for syntax errors, unknown functions and unknown variables", () => {
    expect(() => compileExpression("if(n==3,")).toThrow(SpecError);
    expect(() => compileExpression("bogus(1)")).toThrow(SpecError);
    expect(() => compileExpression("qq + 1")).toThrow(SpecError);
  });

  it("rejects expressions nested beyond the depth limit with SpecError", () => {
    expect(() => compileExpression("(".repeat(500) + "1" + ")".repeat(500))).toThrow(
      SpecError,
    );
    expect(() => compileExpression("not ".repeat(500) + "s")).toThrow(SpecError);
    expect(() => compileExpression("-".repeat(500) + "s")).toThrow(SpecError);
  });

  it("accepts nesting below the limit", () => {
    const depth = 90;
    const src = "(".repeat(depth) + "1+2" + ")".repeat(depth);
    expect(compileExpression(src)(env())).toBe(3);
  });

  it("accepts nesting exactly at the depth limit and rejects one past it", () => {
    // MAX_DEPTH is 100 in src/simulation/expression.ts; the check is
    // `depth > MAX_DEPTH`, so exactly at the cap must still parse.
    const atLimit = "(".repeat(100) + "1+2" + ")".repeat(100);
    expect(compileExpression(atLimit)(env())).toBe(3);
    const overLimit = "(".repeat(101) + "1" + ")".repeat(101);
    expect(() => compileExpression(overLimit)).toThrow(SpecError);
  });
});

// --- coordinate bindings (regression: 3D y/z were both mapped to axis 0) ----

import { Simulation } from "../src/simulation/simulation";
import type { ModelSpec } from "../src/simulation/types";

function coordModel(
  source: string,
  dimensions: 1 | 2 | 3,
  update: "synchronous" | "sequential" = "synchronous",
): ModelSpec {
  return {
    id: "coords",
    name: "Coordinate Probe",
    dimensions,
    states: 2,
    dtype: "int32",
    neighborhood: { type: "moore", radius: 1 },
    boundary: "dead",
    background: 0,
    update,
    rule: { type: "expression", source },
  };
}

describe("expression coordinate bindings (SEMANTICS 5.11)", () => {
  for (const update of ["synchronous", "sequential"] as const) {
    it(`maps y to the middle axis in 3D (${update})`, () => {
      const sim = new Simulation(coordModel("if(y == 0 and x == 0, 1, 0)", 3, update), {
        shape: [2, 2, 4],
        initialize: false,
      });
      sim.step();
      expect(sim.grid.get([0, 0, 0])).toBe(1);
      expect(sim.grid.get([1, 0, 0])).toBe(1);
      expect(sim.grid.get([0, 1, 0])).toBe(0);
      expect(sim.grid.get([0, 0, 1])).toBe(0);
    });

    it(`distinguishes all three axes in 3D (${update})`, () => {
      const sim = new Simulation(
        coordModel("if(z == 1 and y == 1 and x == 3, 1, 0)", 3, update),
        { shape: [2, 2, 4], initialize: false },
      );
      sim.step();
      expect(sim.grid.get([1, 1, 3])).toBe(1);
      const total = Array.from(sim.grid.data).reduce((a, b) => a + b, 0);
      expect(total).toBe(1);
    });
  }

  it("maps x/y in 2D", () => {
    const sim = new Simulation(coordModel("if(y == 2 and x == 3, 1, 0)", 2), {
      shape: [4, 5],
      initialize: false,
    });
    sim.step();
    expect(sim.grid.get([2, 3])).toBe(1);
    const total = Array.from(sim.grid.data).reduce((a, b) => a + b, 0);
    expect(total).toBe(1);
  });

  it("treats y as 0 in 1D", () => {
    const all = new Simulation(coordModel("if(y == 0, 1, 0)", 1), {
      shape: [6],
      initialize: false,
    });
    all.step();
    expect(Array.from(all.grid.data)).toEqual([1, 1, 1, 1, 1, 1]);

    const one = new Simulation(coordModel("if(x == 2, 1, 0)", 1), {
      shape: [6],
      initialize: false,
    });
    one.step();
    expect(Array.from(one.grid.data)).toEqual([0, 0, 1, 0, 0, 0]);
  });
});
