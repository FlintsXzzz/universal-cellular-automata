import type { BoundaryType, Dtype, Frame } from "./types";

export const MAX_CELLS = 1 << 24;
export const MAX_STATES = 65536;
export const MAX_OFFSETS = 4096;

export class SpecError extends Error {
  readonly code: string;
  readonly message: string;
  readonly path: string;

  constructor(code: string, message: string, path: string = "") {
    super(`${code}: ${message}` + (path ? ` (at ${path})` : ""));
    this.name = "SpecError";
    this.code = code;
    this.message = message;
    this.path = path;
  }

  asDict(): { code: string; message: string; path: string } {
    return { code: this.code, message: this.message, path: this.path };
  }
}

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
    const sorted = Array.from(uniq.values()).sort((a, b) => {
      const c = lexCompare(a, b);
      return c;
    });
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
    throw new SpecError(
      "bad_neighborhood",
      "radius must be >= 1",
      "neighborhood.radius",
    );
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
    throw new SpecError(
      "too_many_offsets",
      `${predicted} > ${MAX_OFFSETS}`,
      "neighborhood",
    );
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
    throw new SpecError(
      "too_many_offsets",
      `${out.length} > ${MAX_OFFSETS}`,
      "neighborhood",
    );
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

export interface GridSpec {
  shape: number[];
  boundary: BoundaryType;
  background: number;
  offsets: number[][];
}

export function validateShape(
  shape: number[],
  dimensions: number,
): number[] {
  if (shape.length !== dimensions) {
    throw new SpecError(
      "bad_shape",
      `shape ${shape} has ${shape.length} axes, model has ${dimensions}`,
      "shape",
    );
  }
  for (let i = 0; i < shape.length; i++) {
    const s = shape[i];
    if (typeof s !== "number" || !Number.isInteger(s) || s < 1) {
      throw new SpecError(
        "bad_shape",
        `axis ${i} size ${s} must be a positive integer`,
        "shape",
      );
    }
  }
  let cells = 1;
  for (const s of shape) cells *= s;
  if (cells > MAX_CELLS) {
    throw new SpecError(
      "too_large",
      `${cells} cells exceeds limit ${MAX_CELLS}`,
      "shape",
    );
  }
  return shape.slice();
}

export function cellCount(shape: number[]): number {
  let n = 1;
  for (const s of shape) n *= s;
  return n;
}

export function coordAt(shape: number[], i: number): number[] {
  const dims = shape.length;
  if (dims === 1) return [i];
  if (dims === 2) {
    const w = shape[1];
    return [Math.floor(i / w), i % w];
  }
  const h = shape[1];
  const w = shape[2];
  const wh = h * w;
  const z = Math.floor(i / wh);
  const y = Math.floor((i % wh) / w);
  const x = i % w;
  return [z, y, x];
}

function flatIndex(shape: number[], coord: number[]): number {
  const dims = shape.length;
  if (dims === 1) return coord[0];
  if (dims === 2) return coord[0] * shape[1] + coord[1];
  return (coord[0] * shape[1] + coord[1]) * shape[2] + coord[2];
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

export class Grid {
  shape: number[];
  dtype: Dtype;
  data: Int32Array | Float32Array;
  boundary: BoundaryType;
  background: number;

  constructor(
    data: Int32Array | Float32Array,
    shape: number[],
    dtype: Dtype,
    boundary: BoundaryType,
    background: number,
  ) {
    this.data = data;
    this.shape = shape;
    this.dtype = dtype;
    this.boundary = boundary;
    this.background = background;
  }

  get dims(): number {
    return this.shape.length;
  }

  get cellCount(): number {
    return cellCount(this.shape);
  }

  get(coord: number[]): number {
    const i = flatIndex(this.shape, coord);
    return this.data[i] as number;
  }

  set(coord: number[], v: number): void {
    const i = flatIndex(this.shape, coord);
    this.data[i] = v;
  }

  clone(): Grid {
    const data =
      this.dtype === "float32"
        ? new Float32Array(this.data as Float32Array)
        : new Int32Array(this.data as Int32Array);
    return new Grid(data, this.shape.slice(), this.dtype, this.boundary, this.background);
  }

  fill(v: number): void {
    const d = this.data;
    for (let i = 0; i < d.length; i++) d[i] = v;
  }

  toFrame(): Frame {
    const out: number[] = new Array<number>(this.data.length);
    for (let i = 0; i < this.data.length; i++) {
      out[i] = this.data[i] as number;
    }
    return { shape: this.shape.slice(), dtype: this.dtype, data: out };
  }

  static fromFrame(frame: Frame): Grid {
    const n = frame.data.length;
    const data =
      frame.dtype === "float32"
        ? new Float32Array(n)
        : new Int32Array(n);
    for (let i = 0; i < n; i++) data[i] = frame.data[i];
    return new Grid(data, frame.shape.slice(), frame.dtype, "dead", 0);
  }
}
