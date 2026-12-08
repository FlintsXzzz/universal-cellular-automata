/** Boundary index resolution and neighbour reads (SEMANTICS §3). */

import type { BoundaryType } from "./types";
import type { Grid } from "./grid";

export function resolveIndex(
  p: number,
  n: number,
  boundary: BoundaryType,
): number | null {
  if (boundary === "periodic") {
    return ((p % n) + n) % n;
  }
  if (boundary === "dead") {
    return p >= 0 && p < n ? p : null;
  }
  if (boundary === "reflective") {
    let q = p;
    while (q < 0 || q >= n) {
      if (q < 0) q = -q - 1;
      else q = 2 * n - q - 1;
    }
    return q;
  }
  // clamp
  return p < 0 ? 0 : p > n - 1 ? n - 1 : p;
}

export function neighborValues(
  grid: Grid,
  coord: number[],
  offsets: number[][],
  boundary: BoundaryType,
  background: number,
): number[] {
  return neighborValuesInto(grid, coord, offsets, boundary, background, []);
}

/** ``neighborValues`` into a caller-owned buffer (reused across cells). */
export function neighborValuesInto(
  grid: Grid,
  coord: number[],
  offsets: number[][],
  boundary: BoundaryType,
  background: number,
  out: number[],
): number[] {
  const shape = grid.shape;
  const dims = shape.length;
  const data = grid.data;
  out.length = 0;
  for (const off of offsets) {
    // Accumulate the row-major flat index directly: no per-neighbour array.
    let flat = 0;
    let stride = 1;
    let dead = false;
    for (let a = dims - 1; a >= 0; a--) {
      const resolved = resolveIndex(coord[a] + (off[a] ?? 0), shape[a], boundary);
      if (resolved === null) {
        dead = true;
        break;
      }
      flat += resolved * stride;
      stride *= shape[a];
    }
    out.push(dead ? background : (data[flat] as number));
  }
  return out;
}
