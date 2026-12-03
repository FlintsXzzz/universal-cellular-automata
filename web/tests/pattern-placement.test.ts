import { describe, expect, it } from "vitest";
import { Simulation } from "../src/simulation/simulation";
import { placePattern } from "../src/utils/placement";

import blinker from "../src/patterns/blinker.json";
import block from "../src/patterns/block.json";
import glider from "../src/patterns/glider.json";
import beacon from "../src/patterns/beacon.json";
import pulsar from "../src/patterns/pulsar.json";
import gosper from "../src/patterns/gosper_glider_gun.json";
import lwss from "../src/patterns/lwss.json";
import rPentomino from "../src/patterns/r_pentomino.json";
import toad from "../src/patterns/toad.json";

interface PatternLike {
  width: number;
  height: number;
  cells: number[][];
}

const PATTERNS: Record<string, PatternLike> = {
  blinker: blinker as PatternLike,
  block: block as PatternLike,
  glider: glider as PatternLike,
  beacon: beacon as PatternLike,
  pulsar: pulsar as PatternLike,
  gosper_glider_gun: gosper as PatternLike,
  lwss: lwss as PatternLike,
  r_pentomino: rPentomino as PatternLike,
  toad: toad as PatternLike,
};

describe("pattern placement", () => {
  it("places every pattern with exactly its cell count at expected coordinates", () => {
    for (const [id, pat] of Object.entries(PATTERNS)) {
      const sim = new Simulation("game_of_life", {
        shape: [60, 60],
        seed: 0,
        initialize: false,
      });
      sim.grid.fill(0);
      const placed = placePattern(sim.grid, pat, 30, 30, 1);
      expect(placed, `${id}: placed cell count`).toBe(pat.cells.length);

      const x0 = Math.floor(pat.width / 2);
      const y0 = Math.floor(pat.height / 2);
      const expected: number[] = new Array<number>(60 * 60).fill(0);
      for (const [x, y] of pat.cells) {
        const row = 30 + (y - y0);
        const col = 30 + (x - x0);
        expected[row * 60 + col] = 1;
      }
      const actual: number[] = [];
      for (let i = 0; i < sim.grid.data.length; i++) actual.push(sim.grid.data[i] as number);
      expect(actual, `${id}: expected coordinates`).toEqual(expected);
    }
  });

  it("skips cells outside the grid", () => {
    const sim = new Simulation("game_of_life", { shape: [5, 5], seed: 0, initialize: false });
    sim.grid.fill(0);
    // Target at the corner; most of the glider is off-grid.
    const glider = PATTERNS.glider as PatternLike;
    const placed = placePattern(sim.grid, glider, 0, 0, 1);
    expect(placed).toBeLessThan(glider.cells.length);
    expect(placed).toBeGreaterThan(0);
  });
});
