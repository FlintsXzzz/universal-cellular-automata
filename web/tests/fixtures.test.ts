import { describe, expect, it } from "vitest";
import { readFileSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import { Simulation } from "../src/simulation/simulation";
import { loadLibrary } from "../src/simulation/spec";
import type { ModelSpec } from "../src/simulation/types";

const HERE = dirname(fileURLToPath(import.meta.url));
const ROOT = join(HERE, "..", "..");
const MANIFEST_PATH = join(ROOT, "shared", "fixtures", "manifest.json");

interface FixtureCase {
  model: string;
  case: string;
  path: string;
}

interface Fixture {
  model: string;
  case: string;
  note: string;
  shape: number[];
  seed: number;
  dtype: string;
  update: string;
  boundary: string;
  generations: number;
  initial: number[];
  frames: number[][];
}

function loadFixture(relPath: string): Fixture {
  const raw = JSON.parse(readFileSync(join(ROOT, "shared", "fixtures", relPath), "utf8"));
  const fixture: Fixture = {
    model: raw.model,
    case: raw.case,
    note: raw.note ?? "",
    shape: raw.shape,
    seed: raw.seed,
    dtype: raw.dtype,
    update: raw.update,
    boundary: raw.boundary,
    generations: raw.generations,
    initial: raw.initial,
    frames: raw.frames,
  };
  return fixture;
}

function flatData(sim: Simulation): number[] {
  const d = sim.grid.data;
  const out: number[] = [];
  for (let i = 0; i < d.length; i++) out.push(d[i] as number);
  return out;
}

describe("Shared fixture conformance (primary gate)", () => {
  it("manifest is loaded and non-empty", () => {
    const manifest = JSON.parse(readFileSync(MANIFEST_PATH, "utf8")) as {
      cases: FixtureCase[];
      version: string;
    };
    expect(manifest.cases.length).toBeGreaterThanOrEqual(25);
  });

  const manifest = JSON.parse(readFileSync(MANIFEST_PATH, "utf8")) as {
    cases: FixtureCase[];
  };

  for (const c of manifest.cases) {
    it(`replays fixture ${c.model}/${c.case}`, () => {
      const fixture = loadFixture(c.path);
      const lib = loadLibrary();
      const base = lib[fixture.model];
      if (base === undefined) throw new Error(`unknown fixture model ${fixture.model}`);
      const model: ModelSpec = {
        ...base,
        boundary: fixture.boundary as ModelSpec["boundary"],
        update: fixture.update as ModelSpec["update"],
      };
      const sim = new Simulation(model, {
        shape: fixture.shape,
        seed: fixture.seed,
        initialize: false,
      });
      const dtype = fixture.dtype;
      const arr = sim.grid.data;
      const target = dtype === "float32" ? (arr as Float32Array) : (arr as Int32Array);
      for (let i = 0; i < fixture.initial.length; i++) {
        target[i] = dtype === "float32" ? Number(fixture.initial[i]) : Math.round(Number(fixture.initial[i]));
      }
      sim.generation = 0;

      for (let g = 0; g < fixture.frames.length; g++) {
        sim.step();
        const actual = flatData(sim);
        const expected = fixture.frames[g];
        if (dtype === "float32") {
          let maxDelta = 0;
          for (let i = 0; i < actual.length; i++) {
            const delta = Math.abs(actual[i] - Number(expected[i]));
            if (delta > maxDelta) maxDelta = delta;
          }
          expect(
            maxDelta,
            `${fixture.model}/${fixture.case} gen ${g + 1}: max|delta|=${maxDelta}`,
          ).toBeLessThanOrEqual(1e-6);
        } else {
          for (let i = 0; i < actual.length; i++) {
            expect(
              actual[i],
              `${fixture.model}/${fixture.case} gen ${g + 1} cell ${i}: expected ${expected[i]}, got ${actual[i]}`,
            ).toBe(Math.round(Number(expected[i])));
          }
        }
      }
    });
  }
});
