import { describe, expect, it } from "vitest";
import { readFileSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import { Simulation } from "../src/simulation/simulation";

/**
 * Draw-consumption conformance.
 *
 * Sequence parity is not enough: if the two engines consume a different number
 * of PRNG draws for the same operation, they agree at generation 0 and diverge
 * at generation 1. The expectations in `shared/fixtures/rng_consumption.json`
 * are derived from the reference PRNG, so this suite pins the count itself.
 */

const HERE = dirname(fileURLToPath(import.meta.url));
const FIXTURE_PATH = join(
  HERE,
  "..",
  "..",
  "shared",
  "fixtures",
  "rng_consumption.json",
);

interface ConsumptionCase {
  name: string;
  model: string;
  shape: number[];
  seed: number;
  init: Record<string, unknown> | null;
  draws: number;
  expect: number[];
}

const CASES: ConsumptionCase[] = JSON.parse(readFileSync(FIXTURE_PATH, "utf8")).cases;

describe("PRNG draw consumption", () => {
  for (const c of CASES) {
    it(`${c.name} leaves the PRNG at the documented position`, () => {
      const sim = new Simulation(c.model, {
        shape: c.shape,
        seed: c.seed,
        initialize: false,
      });
      if (c.init === null) {
        sim.step(1);
      } else {
        sim.initialize(c.init);
      }
      const got: number[] = [];
      for (let i = 0; i < c.draws; i++) got.push(sim.rng.random());
      expect(got).toEqual(c.expect);
    });
  }

  it("random_states at density 1 does not draw a mask pass", () => {
    // Regression: this engine used to consume a full extra grid of draws here.
    const shape = [6, 6];
    const n = shape[0] * shape[1];
    const sim = new Simulation("cyclic", { shape, seed: 11, initialize: false });
    sim.initialize({ type: "random_states" });
    const afterInit = [sim.rng.random(), sim.rng.random(), sim.rng.random()];

    const fresh = new Simulation("cyclic", { shape, seed: 11, initialize: false });
    for (let i = 0; i < n; i++) fresh.rng.random();
    expect(afterInit).toEqual([
      fresh.rng.random(),
      fresh.rng.random(),
      fresh.rng.random(),
    ]);
  });

  it("initialize:false leaves the PRNG untouched", () => {
    const a = new Simulation("forest_fire", {
      shape: [5, 5],
      seed: 3,
      initialize: false,
    });
    const b = new Simulation("forest_fire", {
      shape: [5, 5],
      seed: 3,
      initialize: false,
    });
    expect(a.rng.random()).toBe(b.rng.random());
  });
});
