/** Neighbourhood expansion and ordering (SEMANTICS §2). */

import { MAX_OFFSETS } from "./limits";
import { SpecError } from "./errors";

function lexCompare(a: number[], b: number[]): number {
  const n = Math.min(a.length, b.length);
  for (let i = 0; i < n; i++) {
    if (a[i] < b[i]) return -1;
    if (a[i] > b[i]) return 1;
  }
  if (a.length < b.length) return -1;
  if (a.length > b.length) return 1;
  return 0;
}

export function expandOffsets(
  dimensions: number,
  ntype: string,
  radius: number = 1,
  offsets: number[][] | undefined = undefined,
): number[][] {
  if (dimensions !== 1 && dimensions !== 2 && dimensions !== 3) {
    throw new SpecError(
      "bad_dimensions",
      `dimensions must be 1, 2 or 3, got ${dimensions}`,
      "dimensions",
    );
  }
  if (ntype === "custom") {
    if (offsets === undefined || offsets.length === 0) {
      throw new SpecError(
        "bad_neighborhood",
        "custom neighborhood requires offsets",
        "neighborhood.offsets",
      );
    }
    const out: number[][] = [];
    for (const o of offsets) {
      const t: number[] = [];
      for (const v of (o ?? [])) {
        if (typeof v !== "number" || !Number.isInteger(v)) {
          throw new SpecError(
            "bad_neighborhood",
            `offset component ${String(v)} must be an integer`,
            "neighborhood.offsets",
          );
        }
        t.push(v);
      }
      if (t.length !== dimensions) {
        throw new SpecError(
          "bad_neighborhood",
          `offset ${t} has ${t.length} components, expected ${dimensions}`,
          "neighborhood.offsets",
        );
      }
      if (t.every((v) => v === 0)) {
        throw new SpecError(
          "bad_neighborhood",
          "zero offset is not a neighbor",
          "neighborhood.offsets",
        );
      }
      out.push(t);
    }
    const uniq = new Map<string, number[]>();
    for (const o of out) {
      const key = o.join(",");
      if (!uniq.has(key)) uniq.set(key, o);
    }
    const sorted = Array.from(uniq.values()).sort((a, b) => lexCompare(a, b));
    if (sorted.length > MAX_OFFSETS) {
      throw new SpecError(
        "too_many_offsets",
        `${sorted.length} > ${MAX_OFFSETS}`,
        "neighborhood.offsets",
      );
    }
    return sorted;
  }
  if (ntype !== "moore" && ntype !== "von_neumann") {
    throw new SpecError(
      "bad_neighborhood",
      `unknown neighborhood type ${ntype}`,
      "neighborhood.type",
    );
  }
  if (!Number.isInteger(radius)) {
    throw new SpecError(
      "bad_neighborhood",
      `radius must be an integer, got ${radius}`,
      "neighborhood.radius",
    );
  }
  if (radius < 1) {
    throw new SpecError("bad_neighborhood", "radius must be >= 1", "neighborhood.radius");
  }
  if (radius > 64) {
    throw new SpecError(
      "too_many_offsets",
      `radius ${radius} exceeds the maximum 64`,
      "neighborhood.radius",
    );
  }
  // Count before enumerating: a large radius must fail fast, not allocate.
  const predicted =
    ntype === "moore"
      ? (2 * radius + 1) ** dimensions - 1
      : l1BallCount(dimensions, radius) - 1;
  if (predicted > MAX_OFFSETS) {
    throw new SpecError("too_many_offsets", `${predicted} > ${MAX_OFFSETS}`, "neighborhood");
  }
  const out: number[][] = [];
  const ranges = Array.from({ length: dimensions }, () => {
    const arr: number[] = [];
    for (let d = -radius; d <= radius; d++) arr.push(d);
    return arr;
  });
  for (const combo of cartesianProduct(ranges)) {
    const ok =
      ntype === "moore"
        ? combo.every((v) => Math.abs(v) <= radius)
        : combo.reduce((s, v) => s + Math.abs(v), 0) <= radius;
    if (ok && combo.some((v) => v !== 0)) out.push(combo);
  }
  out.sort((a, b) => lexCompare(a, b));
  if (out.length > MAX_OFFSETS) {
    throw new SpecError("too_many_offsets", `${out.length} > ${MAX_OFFSETS}`, "neighborhood");
  }
  return out;
}

function l1BallCount(dimensions: number, radius: number): number {
  let ways = new Array<number>(radius + 1).fill(0);
  ways[0] = 1;
  for (let d = 0; d < dimensions; d++) {
    const nxt = new Array<number>(radius + 1).fill(0);
    for (let s = 0; s <= radius; s++) {
      const w = ways[s];
      if (!w) continue;
      nxt[s] += w; // x = 0
      for (let k = 1; k <= radius - s; k++) nxt[s + k] += 2 * w; // x = +/- k
    }
    ways = nxt;
  }
  return ways.reduce((a, b) => a + b, 0);
}

function cartesianProduct(ranges: number[][]): number[][] {
  const result: number[][] = [[]];
  for (const range of ranges) {
    const next: number[][] = [];
    for (const prefix of result) {
      for (const v of range) next.push([...prefix, v]);
    }
    result.length = 0;
    result.push(...next);
  }
  return result;
}
