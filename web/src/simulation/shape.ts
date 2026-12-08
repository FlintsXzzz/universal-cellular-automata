/** Grid shape validation and flat-index coordinate maths (SEMANTICS §1). */

import { MAX_CELLS } from "./limits";
import { SpecError } from "./errors";

export function validateShape(shape: number[], dimensions: number): number[] {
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
