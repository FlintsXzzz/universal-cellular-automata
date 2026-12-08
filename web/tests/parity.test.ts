import { describe, expect, it } from "vitest";
import { readFileSync } from "node:fs";
import { join } from "node:path";
import { fileURLToPath } from "node:url";
import { Simulation } from "../src/simulation/simulation";
import type { ModelSpec } from "../src/simulation/types";

const HERE = fileURLToPath(new URL(".", import.meta.url));
const ROOT = join(HERE, "..", "..");
const CASES = JSON.parse(
  readFileSync(join(ROOT, "shared", "parity", "cases.json"), "utf8"),
).cases as ParityCase[];
const EXPECTED = JSON.parse(
  readFileSync(join(ROOT, "shared", "parity", "expected.json"), "utf8"),
) as {
  cases: { id: string; dtype: string; shape: number[]; frames: number[][]; draws?: number }[];
  unsupported: { id: string; error: string }[];
  out_of_contract: { id: string; reason: string }[];
};
const EXPECTED_BY_ID = new Map(EXPECTED.cases.map((c) => [c.id, c]));
const UNSUPPORTED = new Set(EXPECTED.unsupported.map((c) => c.id));
const OUT_OF_CONTRACT = new Set(EXPECTED.out_of_contract.map((c) => c.id));
const TOL = 1e-6;

interface ParityCase {
  id: string;
  category: string;
  note: string;
  rule: string;
  model_id: string;
  model: ModelSpec;
  shape: number[];
  generations: number;
  seed: number;
  dtype: string;
  update: string;
  boundary: string;
  initial?: number[];
  init?: Record<string, unknown> | null;
  unsupported?: string | null;
}

function runCase(c: ParityCase): number[][] {
  const sim = new Simulation(c.model, {
    shape: c.shape,
    seed: c.seed,
    initialize: false,
  });
  if (c.init) {
    sim.initialize(c.init);
    return [Array.from(sim.grid.data)];
  }
  sim.initialize({ type: "from_array", data: c.initial });
  const frames: number[][] = [];
  for (let i = 0; i < c.generations; i++) {
    sim.step();
    frames.push(Array.from(sim.grid.data));
  }
  return frames;
}

function maxDelta(a: number[], b: number[]): number {
  let m = 0;
  for (let i = 0; i < a.length; i++) {
    const d = Math.abs((a[i] as number) - (b[i] as number));
    if (d > m) m = d;
  }
  return m;
}

describe("cross-engine parity (reference-backed cases)", () => {
  it("fixture inventory is stable", () => {
    expect(CASES.length).toBe(207);
    expect(EXPECTED.cases.length).toBe(202);
    expect(EXPECTED.unsupported.length).toBe(0);
    expect(OUT_OF_CONTRACT.size).toBe(5);
    expect(EXPECTED.cases.filter((c) => c.draws !== undefined).length).toBe(18);
  });

  for (const c of CASES) {
    if (UNSUPPORTED.has(c.id) || OUT_OF_CONTRACT.has(c.id)) continue;
    it(`${c.id} matches the reference`, () => {
      const want = EXPECTED_BY_ID.get(c.id);
      expect(want).toBeDefined();
      const got = runCase(c);
      expect(got.length).toBe(want!.frames.length);
      expect(want!.frames.length).toBe(c.init ? 1 : c.generations);
      if (c.dtype === "float32") {
        for (let gen = 0; gen < got.length; gen++) {
          expect((got[gen] as number[]).length).toBe(
            (want!.frames[gen] as number[]).length,
          );
          const delta = maxDelta(got[gen] as number[], want!.frames[gen] as number[]);
          expect(delta, `generation ${gen}: max |Δ| ${delta}`).toBeLessThanOrEqual(TOL);
        }
      } else {
        expect(got).toEqual(want!.frames);
      }
    });
  }
});

describe("expression parity coverage (reference-backed)", () => {
  it("all expression cases are reference-backed", () => {
    const expr = CASES.filter((c) => c.rule === "expression");
    expect(expr.length).toBe(33);
    for (const c of expr) expect(UNSUPPORTED.has(c.id)).toBe(false);
  });

  it("a constant expression broadcasts over the grid", () => {
    const model: ModelSpec = {
      id: "scalar_expr",
      name: "scalar-expr",
      dimensions: 2,
      states: 2,
      dtype: "int32",
      neighborhood: { type: "moore", radius: 1 },
      boundary: "dead",
      update: "synchronous",
      background: 0,
      rule: { type: "expression", source: "if(pi > 3 and e > 2, 1, 0)" },
    };
    const sim = new Simulation(model, { shape: [4, 4], initialize: true });
    sim.step();
    expect(sim.grid.shape).toEqual([4, 4]);
    expect(Array.from(sim.grid.data)).toEqual(new Array(16).fill(1));
  });
});
