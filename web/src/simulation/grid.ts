/** Dense grid storage (SEMANTICS §1). Boundary and shape helpers live in
 * `boundary.ts` and `shape.ts`. */

import type { BoundaryType, Dtype, Frame } from "./types";
import { cellCount } from "./shape";

export interface GridSpec {
  shape: number[];
  boundary: BoundaryType;
  background: number;
  offsets: number[][];
}

function flatIndex(shape: number[], coord: number[]): number {
  const dims = shape.length;
  if (dims === 1) return coord[0];
  if (dims === 2) return coord[0] * shape[1] + coord[1];
  return (coord[0] * shape[1] + coord[1]) * shape[2] + coord[2];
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
