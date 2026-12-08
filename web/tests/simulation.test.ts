import { describe, expect, it } from "vitest";
import { Simulation } from "../src/simulation/simulation";
import { SpecError } from "../src/simulation/errors";
import { loadLibrary } from "../src/simulation/spec";
import type { ModelSpec } from "../src/simulation/types";

function flatData(sim: Simulation): number[] {
  const d = sim.grid.data;
  const out: number[] = [];
  for (let i = 0; i < d.length; i++) out.push(d[i] as number);
  return out;
}
describe("Simulation behaviour (docs/SEMANTICS.md)", () => {
  it("blinker is a period-2 oscillator", () => {
    const sim = new Simulation("game_of_life", { shape: [5, 5], seed: 0, initialize: false });
    sim.grid.set([2, 0], 1);
    sim.grid.set([2, 1], 1);
    sim.grid.set([2, 2], 1);
    const initial = flatData(sim);
    sim.step();
    const after1 = flatData(sim);
    expect(after1.reduce((a, b) => a + b, 0)).toBe(3);
    expect(after1).not.toEqual(initial);
    sim.step();
    expect(flatData(sim)).toEqual(initial);
  });

  it("glider translates (+1,+1) every 4 generations", () => {
    const sim = new Simulation("game_of_life", { shape: [12, 12], seed: 0, initialize: false });
    sim.grid.set([5, 6], 1);
    sim.grid.set([6, 7], 1);
    sim.grid.set([7, 5], 1);
    sim.grid.set([7, 6], 1);
    sim.grid.set([7, 7], 1);
    const initial = flatData(sim);
    sim.step(4);
    const expected: number[] = new Array<number>(initial.length).fill(0);
    const h = 12;
    const w = 12;
    for (let y = 1; y < h; y++) {
      for (let x = 1; x < w; x++) {
        expected[y * w + x] = initial[(y - 1) * w + (x - 1)];
      }
    }
    expect(flatData(sim)).toEqual(expected);
  });

  it("stepBack restores the previous generation", () => {
    const sim = new Simulation("game_of_life", { shape: [16, 16], seed: 5, initialize: false });
    sim.grid.fill(0);
    sim.grid.set([3, 3], 1);
    const before = flatData(sim);
    const genBefore = sim.generation;
    sim.step();
    sim.stepBack();
    expect(flatData(sim)).toEqual(before);
    expect(sim.generation).toBe(genBefore);
  });

  it("history is capped at the configured limit", () => {
    const sim = new Simulation("game_of_life", {
      shape: [16, 16],
      seed: 5,
      initialize: false,
      historyLimit: 3,
    });
    for (let i = 0; i < 5; i++) sim.step();
    expect(sim.canStepBack()).toBe(true);
    sim.stepBack();
    sim.stepBack();
    sim.stepBack();
    expect(sim.canStepBack()).toBe(false);
    expect(() => sim.stepBack()).toThrow();
  });

  it("statistics report population/density/stateCounts/entropy", () => {
    const sim = new Simulation("game_of_life", { shape: [8, 8], seed: 0, initialize: false });
    sim.grid.fill(1);
    const st = sim.statistics();
    expect(st.population).toBe(64);
    expect(st.density).toBe(1);
    expect(st.stateCounts).toEqual([0, 64]);
    expect(st.entropy).toBe(0);
  });

  it("toDict/fromDict round-trip", () => {
    const sim = new Simulation("game_of_life", { shape: [4, 4], seed: 0, initialize: false });
    sim.grid.set([0, 0], 1);
    const dict = sim.toDict();
    expect(dict.model).toBe("game_of_life");
    expect(dict.shape).toEqual([4, 4]);
    expect(dict.data).toHaveLength(16);
    const sim2 = Simulation.fromDict(dict);
    expect(flatData(sim2)).toEqual(dict.data);
  });
});

describe("state ingress validation (SEMANTICS 9)", () => {
  it("from_array rejects out-of-range, non-integral and non-array states", () => {
    const sim = new Simulation("game_of_life", { shape: [2, 2], initialize: false });
    expect(() => sim.initialize({ type: "from_array", data: [0, 1, 2, 0] })).toThrow(SpecError);
    expect(() => sim.initialize({ type: "from_array", data: [0, 1.5, 0, 0] })).toThrow(SpecError);
    expect(() => sim.initialize({ type: "from_array", data: [0, -1, 0, 0] })).toThrow(SpecError);
    expect(() => sim.initialize({ type: "from_array", data: "bad" })).toThrow(SpecError);
  });

  it("fromDict rejects out-of-range states and non-integer seed/rngState/generation", () => {
    const sim = new Simulation("game_of_life", { shape: [2, 2], seed: 0, initialize: false });
    const dict = sim.toDict();
    expect(() =>
      Simulation.fromDict({ ...dict, data: dict.data.map((v, i) => (i === 0 ? 2 : v)) }),
    ).toThrow(SpecError);
    expect(() =>
      Simulation.fromDict({ ...dict, data: dict.data.map((v, i) => (i === 0 ? 0.5 : v)) }),
    ).toThrow(SpecError);
    expect(() => Simulation.fromDict({ ...dict, seed: 1.5 })).toThrow(SpecError);
    expect(() => Simulation.fromDict({ ...dict, rngState: 2.5 })).toThrow(SpecError);
    expect(() => Simulation.fromDict({ ...dict, generation: -1 })).toThrow(SpecError);
  });

  it("fromDict validates states with the model dtype, not the payload dtype", () => {
    const restored = Simulation.fromDict({
      model: "lenia",
      shape: [1, 2],
      dtype: "int32", // deliberately wrong: the model is float32
      data: [0.6, 0.4],
    });
    expect(restored.grid.get([0, 0])).toBeCloseTo(0.6, 6);
    expect(restored.grid.get([0, 1])).toBeCloseTo(0.4, 6);
  });

  it("float32 ingress accepts fractions but rejects NaN/Infinity", () => {
    const sim = new Simulation("lenia", { shape: [1, 2], initialize: false });
    expect(() => sim.initialize({ type: "from_array", data: [NaN, 0] })).toThrow(SpecError);
    expect(() => sim.initialize({ type: "from_array", data: [Infinity, 0] })).toThrow(SpecError);
    sim.initialize({ type: "from_array", data: [0.25, 0.75] });
    expect(sim.grid.get([0, 0])).toBeCloseTo(0.25, 6);
    expect(sim.grid.get([0, 1])).toBeCloseTo(0.75, 6);
  });

  it("empty initialization and clear fill spec.background", () => {
    const majority = loadLibrary()["majority"] as ModelSpec;
    const sim = new Simulation({ ...majority, background: 2 }, { shape: [2, 2], initialize: false });
    sim.initialize({ type: "empty" });
    expect(flatData(sim)).toEqual([2, 2, 2, 2]);
    sim.grid.fill(0);
    sim.clear();
    expect(flatData(sim)).toEqual([2, 2, 2, 2]);
  });
});

describe("totalistic table indexing (SEMANTICS 5.4)", () => {
  function totalisticModel(update: "synchronous" | "sequential"): ModelSpec {
    return {
      id: "totalistic_clamp",
      name: "Totalistic clamp probe",
      dimensions: 1,
      states: 3,
      dtype: "int32",
      neighborhood: { type: "moore", radius: 1 },
      boundary: "dead",
      // A negative background makes a dead-boundary neighbour contribute -1,
      // so the neighbour sum can be negative.
      background: -1,
      update,
      rule: { type: "totalistic", include_center: false, table: [2, 0, 0, 0, 0] },
    };
  }

  it("clamps negative sums to table[0] in synchronous mode", () => {
    const sim = new Simulation(totalisticModel("synchronous"), { shape: [3], initialize: false });
    sim.step();
    expect(flatData(sim)).toEqual([2, 2, 2]);
  });

  it("uses the same clamped table for cell-wise updates", () => {
    const sim = new Simulation(totalisticModel("sequential"), { shape: [3], initialize: false });
    sim.step();
    expect(flatData(sim)).toEqual([2, 0, 2]);
  });
});

describe("initialization dimension guards", () => {
  it("rejects centered in 3D and pattern outside 2D", () => {
    const model: ModelSpec = {
      ...(loadLibrary()["game_of_life"] as ModelSpec),
      id: "gol_3d",
      dimensions: 3,
      defaultSize: { depth: 3, height: 4, width: 4 },
    };
    const sim = new Simulation(model, { shape: [3, 4, 4], initialize: false });
    expect(() => sim.initialize({ type: "centered", width: 2, height: 2 })).toThrow(
      SpecError,
    );
    expect(() => sim.initialize({ type: "pattern", name: "glider" })).toThrow(SpecError);
    expect(() => sim.initialize({ type: "noise" })).toThrow(SpecError);
  });
});

describe("continuous boundary accumulation", () => {
  it("accumulates w * background at a dead boundary", () => {
    const model: ModelSpec = {
      id: "continuous_bg",
      name: "continuous background probe",
      dimensions: 2,
      states: 2,
      dtype: "float32",
      neighborhood: { type: "custom", offsets: [[-1, 0], [1, 0], [0, -1], [0, 1]] },
      boundary: "dead",
      background: 1.0,
      update: "synchronous",
      rule: { type: "continuous", radius: 1, mu: 0.5, sigma: 0.2, dt: 0.1 },
    };
    const sim = new Simulation(model, { shape: [3, 3], initialize: false });
    sim.step();
    // Corner has two dead neighbours -> u = 0.5 -> g = 1 -> 0 + 0.1 = 0.1.
    expect(sim.grid.get([0, 0])).toBeCloseTo(0.1, 6);
    // Edge has one dead neighbour (u = 0.25) and interior has none (u = 0);
    // both fall on the negative side of the Gaussian, so they stay clipped.
    expect(sim.grid.get([0, 1])).toBe(0);
    expect(sim.grid.get([1, 1])).toBe(0);
  });
});
