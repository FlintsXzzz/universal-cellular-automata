import { describe, expect, it } from "vitest";
import { Simulation } from "../src/simulation/simulation";
import { placePattern } from "../src/utils/placement";

/**
 * M6 integration scenario (no DOM): a real studio session end-to-end —
 * construct a model, place a verified pattern, read statistics, play forward,
 * step back, reset, and serialise. The studio itself is verified in real Chrome
 * separately; this guards that every button the UI calls actually does what it
 * claims on a real engine instance.
 */

describe("M6 studio scenario (engine-level integration)", () => {
  it("place pattern -> play -> step back -> reset produces real evolution", () => {
    const sim = new Simulation("game_of_life", {
      shape: [40, 40],
      seed: 1,
      initialize: false,
    });

    // PatternLibrary places a verified pattern at centre.
    const placed = placePattern(sim.grid, { width: 3, height: 1, cells: [[0, 0], [1, 0], [2, 0]] }, 18, 20, 1);
    expect(placed).toBe(3);
    expect(sim.statistics().population).toBe(3); // blinker before

    // TransportBar "step".
    sim.step(1);
    expect(sim.generation).toBe(1);
    // A horizontal 3-cell blinker becomes vertical 3-cell in 1 gen; population stable.
    expect(sim.statistics().population).toBe(3);

    // step forward once more
    sim.step(1);
    expect(sim.generation).toBe(2);

    // TransportBar "step back" restores previous generation.
    expect(sim.canStepBack()).toBe(true);
    sim.stepBack();
    expect(sim.generation).toBe(1);
    expect(sim.statistics().population).toBe(3);

    // "reset" returns to generation 0 and clears history.
    sim.reset();
    expect(sim.generation).toBe(0);
    expect(sim.canStepBack()).toBe(false);

    // Import/export round trip.
    const snap = sim.toDict();
    const restored = Simulation.fromDict(JSON.parse(JSON.stringify(snap)));
    expect(restored.generation).toBe(snap.generation);
    expect(Array.from(restored.grid.data)).toEqual(Array.from(sim.grid.data));
  });

  it("rule editor edit produces a different real evolution, not a no-op", () => {
    // Game of Life vs Seeds on the identical seed+init must diverge.
    const a = new Simulation("game_of_life", { shape: [30, 30], seed: 5 });
    const seeds = JSON.parse(JSON.stringify(a.model));
    seeds.id = "edited";
    seeds.rule = { type: "life", birth: [2], survival: [] }; // Seeds-like
    const b = new Simulation(seeds, { shape: [30, 30], seed: 5 });
    a.step(3);
    b.step(3);
    expect(Array.from(a.grid.data)).not.toEqual(Array.from(b.grid.data));
  });

  it("statistics panel values come from the engine and are internally consistent", () => {
    const sim = new Simulation("cyclic", { shape: [24, 24], seed: 2 });
    const s = sim.statistics();
    const cellCount = sim.grid.cellCount;
    expect(cellCount).toBe(24 * 24);
    expect(s.population).toBeGreaterThan(0);
    expect(s.density).toBeCloseTo(s.population / cellCount, 9);
    expect(s.stateCounts.reduce((x, y) => x + y, 0)).toBe(cellCount);
    expect(s.generation).toBe(0);
    expect(typeof s.durationMs).toBe("number");
  });
});
