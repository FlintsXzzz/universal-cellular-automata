/**
 * Run parity cases on the TypeScript engine and emit frames as JSON.
 *
 * Usage (from the repository root):
 *   web/node_modules/.bin/vite-node web/scripts/parity_run.ts <cases.json> <out.json> [case-id ...]
 *
 * This is a development harness, not part of the production bundle. The Vitest
 * parity suite imports `runCase` from here so there is one runner, not two.
 */
import { readFileSync, writeFileSync } from "node:fs";
import { Simulation } from "../src/simulation/simulation";
import type { ModelSpec } from "../src/simulation/types";

export interface ParityCase {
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

export interface CaseResult {
  frames?: number[][];
  generation?: number;
  rngState?: number;
  error?: string;
  unsupported?: string;
}

export function runCase(c: ParityCase): CaseResult {
  try {
    if (c.unsupported) return { unsupported: c.unsupported };
    const sim = new Simulation(c.model, {
      shape: c.shape,
      seed: c.seed,
      initialize: false,
    });
    if (c.init) {
      sim.initialize(c.init);
      return {
        frames: [Array.from(sim.grid.data)],
        generation: sim.generation,
        rngState: sim.rng.getState(),
      };
    }
    sim.initialize({ type: "from_array", data: c.initial });
    const frames: number[][] = [];
    for (let i = 0; i < c.generations; i++) {
      sim.step();
      frames.push(Array.from(sim.grid.data));
    }
    return { frames, generation: sim.generation };
  } catch (err) {
    return { error: err instanceof Error ? `${err.name}: ${err.message}` : String(err) };
  }
}

function main(argv: string[]): number {
  if (argv.length < 4) {
    console.error("usage: parity_run.ts <cases.json> <out.json> [case-id ...]");
    return 2;
  }
  const casesPath = argv[2];
  const outPath = argv[3];
  const only = new Set(argv.slice(4));
  const all = JSON.parse(readFileSync(casesPath, "utf8")) as { cases: ParityCase[] };
  const results: Record<string, CaseResult> = {};
  for (const c of all.cases) {
    if (only.size > 0 && !only.has(c.id)) continue;
    results[c.id] = runCase(c);
  }
  writeFileSync(outPath, JSON.stringify({ engine: "typescript", results }));
  console.log(`typescript: ${Object.keys(results).length} cases -> ${outPath}`);
  return 0;
}

// Only run when executed as a script, not when imported by the test suite
// (Vitest sets VITEST; vite-node does not).
if (process.env.VITEST === undefined) {
  process.exitCode = main(process.argv);
}
