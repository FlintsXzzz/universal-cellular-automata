import { describe, expect, it } from "vitest";
import { Simulation } from "../src/simulation/simulation";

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
