import { describe, expect, it } from "vitest";
import { Simulation } from "../src/simulation/simulation";
import { SpecError } from "../src/simulation/errors";

describe("PRNG state export/restore + seed provenance", () => {
  it("toDict additive keys and rngState", () => {
    const sim = new Simulation("game_of_life", { shape: [4, 4], seed: 123 });
    sim.step();
    const payload = sim.toDict();
    expect(payload.model).toBe("game_of_life");
    expect(payload.shape).toEqual([4, 4]);
    expect(payload.dtype).toBe("int32");
    expect(payload.generation).toBe(1);
    expect(payload.data.length).toBe(16);
    expect(payload.seed).toBe(123);
    expect(payload.rngState).toBe(sim.rng.getState());
    expect("history" in payload).toBe(false);
  });

  it("round trip restores next draw without double or skip", () => {
    const sim = new Simulation("forest_fire", { shape: [4, 4], seed: 99 });
    sim.step();
    const payload = sim.toDict();
    const restored = Simulation.fromDict(payload);
    const originalNext = Array.from(sim.step().grid.data);
    const restoredNext = Array.from(restored.step().grid.data);
    expect(restoredNext).toEqual(originalNext);
    expect(restored.rng.getState()).toBe(sim.rng.getState());
  });

  it("absent rng fields preserve current seed-zero fresh rng", () => {
    const sim = new Simulation("game_of_life", { shape: [4, 4], seed: 999 });
    sim.step();
    const payload = sim.toDict();
    const restored = Simulation.fromDict({ ...payload, seed: undefined, rngState: undefined });
    expect(restored.seed).toBe(0);
  });

  it("seed provenance is not rngState", () => {
    const sim = new Simulation("forest_fire", { shape: [4, 4], seed: 99 });
    sim.step();
    const payload = sim.toDict();
    expect(payload.seed).toBe(99);
    expect(payload.rngState).toBe(sim.rng.getState());
  });

  it("rejects non-integer seed/rngState on restore", () => {
    const sim = new Simulation("game_of_life", { shape: [4, 4], seed: 0, initialize: false });
    const payload = sim.toDict();
    expect(() => Simulation.fromDict({ ...payload, seed: 1.5 })).toThrow(SpecError);
    expect(() => Simulation.fromDict({ ...payload, rngState: 2.5 })).toThrow(SpecError);
  });

  it("rngState wins over the seed for continuation", () => {
    const sim = new Simulation("forest_fire", { shape: [4, 4], seed: 99 });
    sim.step();
    const payload = sim.toDict();
    // A different seed is provenance only; the restored RNG must continue
    // from the exported state.
    const restored = Simulation.fromDict({ ...payload, seed: 1234 });
    expect(restored.rng.getState()).toBe(payload.rngState);
    expect(Array.from(restored.step().grid.data)).toEqual(Array.from(sim.step().grid.data));
  });
});
