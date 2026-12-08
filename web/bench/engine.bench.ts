/**
 * TypeScript engine micro-benchmarks.
 *
 * Run with `npm run bench` (vitest bench). Numbers are indicative: a browser
 * JIT and this node process can differ, but the relative ordering is useful.
 */

import { bench, describe } from "vitest";
import { Simulation } from "../src/simulation/simulation";
import { loadLibrary } from "../src/simulation/spec";
import type { ModelSpec } from "../src/simulation/types";

const LIB = loadLibrary();

function make(id: string, shape: number[], overrides: Partial<ModelSpec> = {}): Simulation {
  const model = { ...(LIB[id] as ModelSpec), ...overrides };
  return new Simulation(model, { shape, seed: 0 });
}

describe("TypeScript engine", () => {
  const life = make("game_of_life", [80, 120]);
  bench("life 120x80 synchronous", () => {
    life.step();
  });

  const lifeLarge = make("game_of_life", [300, 400]);
  bench("life 400x300 synchronous", () => {
    lifeLarge.step();
  });

  const fire = make("forest_fire", [300, 400]);
  bench("forest_fire 400x300 synchronous", () => {
    fire.step();
  });

  const lenia = make("lenia", [100, 100]);
  bench("lenia 100x100 synchronous", () => {
    lenia.step();
  });

  const sequential = make("game_of_life", [80, 120], { update: "sequential" });
  bench("life 120x80 sequential", () => {
    sequential.step();
  });
});
