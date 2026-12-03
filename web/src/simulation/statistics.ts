import type { Dtype, Statistics } from "./types";
import { Grid } from "./grid";

export function computeStatistics(
  grid: Grid,
  states: number,
  dtype: Dtype,
  generation: number,
): Statistics {
  const n = grid.cellCount;
  const data = grid.data;
  let population: number;
  let counts: number[];
  if (dtype === "float32") {
    let pop = 0;
    for (let i = 0; i < data.length; i++) {
      if ((data[i] as number) > 0.5) pop += 1;
    }
    population = pop;
    counts = [pop, data.length - pop];
  } else {
    counts = new Array<number>(states).fill(0);
    for (let i = 0; i < data.length; i++) {
      const v = data[i] as number;
      if (v >= 0 && v < states) counts[v] += 1;
    }
    population = data.length - counts[0];
  }
  const density = population / n;
  let entropy = 0;
  for (const c of counts) {
    if (c > 0) {
      const p = c / n;
      entropy -= p * Math.log2(p);
    }
  }
  return {
    generation,
    population,
    density,
    stateCounts: counts,
    entropy,
    durationMs: 0,
  };
}
