import { Mulberry32 } from "./rng";
import type { EvalContext } from "./types";
import { SpecError } from "./grid";
import type { BoundaryType } from "./types";
import type { ExpressionEnv } from "./expression";
import { compileExpression } from "./expression";
import { Grid, coordAt, neighborValues } from "./grid";
import type { RuleSpec } from "./types";

export interface Rule {
  kind: string;
  offsets: number[][];
  /** Optional hook run once per generation before any cell is evaluated. */
  beginGeneration?(grid: Grid, ctx: EvalContext): void;
  stepSync(grid: Grid, ctx: EvalContext): Grid;
  cellValue(
    grid: Grid,
    coord: number[],
    rng: Mulberry32,
    ctx: EvalContext,
  ): number;
}

function includes(list: number[], v: number): boolean {
  for (const x of list) if (x === v) return true;
  return false;
}

function sortedUnique(values: number[]): number[] {
  const set = new Set<number>(values);
  return Array.from(set).sort((a, b) => a - b);
}

function countEqual(nbrs: number[], v: number): number {
  let c = 0;
  for (const x of nbrs) if (x === v) c += 1;
  return c;
}

function sumValues(nbrs: number[]): number {
  let s = 0;
  for (const x of nbrs) s += x;
  return s;
}

function anyEqual(nbrs: number[], v: number): boolean {
  for (const x of nbrs) if (x === v) return true;
  return false;
}

function resolveCell(p: number, n: number, boundary: BoundaryType): number | null {
  if (boundary === "periodic") return ((p % n) + n) % n;
  if (boundary === "dead") return p >= 0 && p < n ? p : null;
  if (boundary === "reflective") {
    let q = p;
    while (q < 0 || q >= n) {
      if (q < 0) q = -q - 1;
      else q = 2 * n - q - 1;
    }
    return q;
  }
  return p < 0 ? 0 : p > n - 1 ? n - 1 : p;
}

function readNeighbor(
  grid: Grid,
  coord: number[],
  off: number[],
): number | null {
  const shape = grid.shape;
  const idx: number[] = [];
  for (let a = 0; a < shape.length; a++) {
    const resolved = resolveCell(coord[a] + (off[a] ?? 0), shape[a], grid.boundary);
    if (resolved === null) return null;
    idx.push(resolved);
  }
  const dims = shape.length;
  if (dims === 1) return grid.data[idx[0]] as number;
  if (dims === 2) return grid.data[idx[0] * shape[1] + idx[1]] as number;
  return grid.data[(idx[0] * shape[1] + idx[1]) * shape[2] + idx[2]] as number;
}

export class LifeRule implements Rule {
  kind = "life";
  offsets: number[][];
  private birth: number[];
  private survival: number[];

  constructor(params: { birth?: number[]; survival?: number[] }, offsets: number[][]) {
    this.offsets = offsets;
    this.birth = sortedUnique(params.birth ?? [3]);
    this.survival = sortedUnique(params.survival ?? [2, 3]);
  }

  stepSync(grid: Grid, ctx: EvalContext): Grid {
    void ctx;
    const out = grid.clone();
    const n = grid.cellCount;
    for (let i = 0; i < n; i++) {
      const coord = coordAt(grid.shape, i);
      const state = grid.get(coord);
      const nbrs = neighborValues(grid, coord, this.offsets, grid.boundary, grid.background);
      const cnt = countEqual(nbrs, 1);
      const next = state === 1 ? includes(this.survival, cnt) : includes(this.birth, cnt);
      out.set(coord, next ? 1 : 0);
    }
    return out;
  }

  cellValue(grid: Grid, coord: number[], rng: Mulberry32, ctx: EvalContext): number {
    void grid;
    void rng;
    void ctx;
    const nbrs = neighborValues(grid, coord, this.offsets, grid.boundary, grid.background);
    const cnt = countEqual(nbrs, 1);
    const state = grid.get(coord);
    const next = state === 1 ? includes(this.survival, cnt) : includes(this.birth, cnt);
    return next ? 1 : 0;
  }
}

export class GenerationsRule implements Rule {
  kind = "generations";
  offsets: number[][];
  private birth: number[];
  private survival: number[];
  private dying: number;

  constructor(
    params: { birth?: number[]; survival?: number[] },
    states: number,
    offsets: number[][],
  ) {
    this.offsets = offsets;
    this.birth = sortedUnique(params.birth ?? [2]);
    this.survival = sortedUnique(params.survival ?? []);
    this.dying = states - 1;
  }

  stepSync(grid: Grid, ctx: EvalContext): Grid {
    void ctx;
    const out = grid.clone();
    const n = grid.cellCount;
    for (let i = 0; i < n; i++) {
      const coord = coordAt(grid.shape, i);
      const state = grid.get(coord);
      const nbrs = neighborValues(grid, coord, this.offsets, grid.boundary, grid.background);
      let live = 0;
      for (const v of nbrs) {
        if (v !== 0 && v !== this.dying) live += 1;
      }
      let next: number;
      if (state === this.dying) next = 0;
      else if (state !== 0 && includes(this.survival, live)) next = state;
      else if (state === 0 && includes(this.birth, live)) next = 1;
      else if (state !== 0) next = state + 1;
      else next = 0;
      out.set(coord, next);
    }
    return out;
  }

  cellValue(grid: Grid, coord: number[], rng: Mulberry32, ctx: EvalContext): number {
    void grid;
    void rng;
    void ctx;
    const nbrs = neighborValues(grid, coord, this.offsets, grid.boundary, grid.background);
    let live = 0;
    for (const v of nbrs) {
      if (v !== 0 && v !== this.dying) live += 1;
    }
    const state = grid.get(coord);
    if (state === this.dying) return 0;
    if (state !== 0 && includes(this.survival, live)) return state;
    if (state === 0 && includes(this.birth, live)) return 1;
    if (state !== 0) return state + 1;
    return 0;
  }
}

export class ElementaryRule implements Rule {
  kind = "elementary";
  offsets: number[][];
  private code: number;

  constructor(code: number, offsets: number[][]) {
    this.offsets = offsets;
    this.code = code;
  }

  stepSync(grid: Grid, ctx: EvalContext): Grid {
    void ctx;
    const out = grid.clone();
    const n = grid.cellCount;
    for (let i = 0; i < n; i++) {
      const coord = coordAt(grid.shape, i);
      const state = grid.get(coord);
      const nbrs = neighborValues(grid, coord, this.offsets, grid.boundary, grid.background);
      const idx = (nbrs[0] << 2) | (state << 1) | nbrs[1];
      out.set(coord, (this.code >> idx) & 1);
    }
    return out;
  }

  cellValue(grid: Grid, coord: number[], rng: Mulberry32, ctx: EvalContext): number {
    void grid;
    void rng;
    void ctx;
    const nbrs = neighborValues(grid, coord, this.offsets, grid.boundary, grid.background);
    const idx = (nbrs[0] << 2) | (grid.get(coord) << 1) | nbrs[1];
    return (this.code >> idx) & 1;
  }
}

export class TotalisticRule implements Rule {
  kind = "totalistic";
  offsets: number[][];
  private includeCenter: boolean;
  /** One normalised table shared by both stepping paths (SEMANTICS 5.4). */
  private table: number[];

  constructor(
    params: { include_center?: boolean; table: number[] },
    states: number,
    offsets: number[][],
  ) {
    this.offsets = offsets;
    this.includeCenter = params.include_center ?? false;
    const raw = params.table ?? [];
    if (!Array.isArray(raw) || raw.length === 0) {
      throw new SpecError("bad_rule", "totalistic rule requires a table", "rule.table");
    }
    for (const v of raw) {
      if (typeof v !== "number" || !Number.isInteger(v)) {
        throw new SpecError(
          "bad_rule",
          "totalistic table must contain integers",
          "rule.table",
        );
      }
    }
    const span = states - 1;
    const expected =
      offsets.length * span + 1 + (this.includeCenter ? span : 0);
    if (raw.length !== expected) {
      throw new SpecError(
        "bad_rule",
        `totalistic table has ${raw.length} entries, expected ${expected}`,
        "rule.table",
      );
    }
    this.table = raw.slice();
  }

  stepSync(grid: Grid, ctx: EvalContext): Grid {
    void ctx;
    const out = grid.clone();
    const n = grid.cellCount;
    const t = this.table;
    for (let i = 0; i < n; i++) {
      const coord = coordAt(grid.shape, i);
      const state = grid.get(coord);
      const nbrs = neighborValues(grid, coord, this.offsets, grid.boundary, grid.background);
      let s = sumValues(nbrs);
      if (this.includeCenter) s += state;
      // Sums can be negative at a dead boundary (negative offsets); clamp to
      // the table's lower bound instead of indexing with -1 (SEMANTICS 5.4).
      const idx = Math.max(0, Math.min(s, t.length - 1));
      out.set(coord, t[idx]);
    }
    return out;
  }

  cellValue(grid: Grid, coord: number[], rng: Mulberry32, ctx: EvalContext): number {
    void grid;
    void rng;
    void ctx;
    const nbrs = neighborValues(grid, coord, this.offsets, grid.boundary, grid.background);
    const state = grid.get(coord);
    let s = sumValues(nbrs);
    if (this.includeCenter) s += state;
    const idx = Math.max(0, Math.min(s, this.table.length - 1));
    return this.table[idx];
  }
}

export class CyclicRule implements Rule {
  kind = "cyclic";
  offsets: number[][];
  private threshold: number;
  private states: number;

  constructor(params: { threshold?: number }, states: number, offsets: number[][]) {
    this.offsets = offsets;
    this.threshold = params.threshold ?? 1;
    this.states = states;
  }

  stepSync(grid: Grid, ctx: EvalContext): Grid {
    void ctx;
    const out = grid.clone();
    const n = grid.cellCount;
    const states = this.states;
    for (let i = 0; i < n; i++) {
      const coord = coordAt(grid.shape, i);
      const state = grid.get(coord);
      const nbrs = neighborValues(grid, coord, this.offsets, grid.boundary, grid.background);
      const nxt = (state + 1) % states;
      const cnt = countEqual(nbrs, nxt);
      out.set(coord, cnt >= this.threshold ? nxt : state);
    }
    return out;
  }

  cellValue(grid: Grid, coord: number[], rng: Mulberry32, ctx: EvalContext): number {
    void grid;
    void rng;
    void ctx;
    const nbrs = neighborValues(grid, coord, this.offsets, grid.boundary, grid.background);
    const state = grid.get(coord);
    const nxt = (state + 1) % this.states;
    const cnt = countEqual(nbrs, nxt);
    return cnt >= this.threshold ? nxt : state;
  }
}

export class MajorityRule implements Rule {
  kind = "majority";
  offsets: number[][];
  private states: number;

  constructor(states: number, offsets: number[][]) {
    this.offsets = offsets;
    this.states = states;
  }

  stepSync(grid: Grid, ctx: EvalContext): Grid {
    void ctx;
    const out = grid.clone();
    const n = grid.cellCount;
    const nOff = this.offsets.length;
    for (let i = 0; i < n; i++) {
      const coord = coordAt(grid.shape, i);
      const state = grid.get(coord);
      const nbrs = neighborValues(grid, coord, this.offsets, grid.boundary, grid.background);
      let bestCount = 0;
      let bestState = state;
      for (let s = 0; s < this.states; s++) {
        const c = countEqual(nbrs, s);
        if (c > bestCount) {
          bestCount = c;
          bestState = s;
        }
      }
      const strict = bestCount * 2 > nOff;
      out.set(coord, strict ? bestState : state);
    }
    return out;
  }

  cellValue(grid: Grid, coord: number[], rng: Mulberry32, ctx: EvalContext): number {
    void grid;
    void rng;
    void ctx;
    const nbrs = neighborValues(grid, coord, this.offsets, grid.boundary, grid.background);
    const nOff = this.offsets.length;
    const state = grid.get(coord);
    let bestCount = 0;
    let bestState = state;
    for (let s = 0; s < this.states; s++) {
      const c = countEqual(nbrs, s);
      if (c > bestCount) {
        bestCount = c;
        bestState = s;
      }
    }
    return bestCount * 2 > nOff ? bestState : state;
  }
}

export class ImmigrationRule implements Rule {
  kind = "immigration";
  offsets: number[][];
  private birth: number[];
  private survival: number[];

  constructor(
    params: { birth?: number[]; survival?: number[] },
    offsets: number[][],
  ) {
    this.offsets = offsets;
    this.birth = sortedUnique(params.birth ?? [3]);
    this.survival = sortedUnique(params.survival ?? [2, 3]);
  }

  stepSync(grid: Grid, ctx: EvalContext): Grid {
    void ctx;
    const out = grid.clone();
    const n = grid.cellCount;
    for (let i = 0; i < n; i++) {
      const coord = coordAt(grid.shape, i);
      const state = grid.get(coord);
      const nbrs = neighborValues(grid, coord, this.offsets, grid.boundary, grid.background);
      let nLive = 0;
      let c1 = 0;
      let c2 = 0;
      for (const v of nbrs) {
        if (v === 1 || v === 2) nLive += 1;
        if (v === 1) c1 += 1;
        if (v === 2) c2 += 1;
      }
      let next: number;
      if (state !== 0) {
        next = includes(this.survival, nLive) ? state : 0;
      } else if (includes(this.birth, nLive)) {
        next = c1 > c2 ? 1 : c2 > c1 ? 2 : 0;
      } else {
        next = 0;
      }
      out.set(coord, next);
    }
    return out;
  }

  cellValue(grid: Grid, coord: number[], rng: Mulberry32, ctx: EvalContext): number {
    void grid;
    void rng;
    void ctx;
    const nbrs = neighborValues(grid, coord, this.offsets, grid.boundary, grid.background);
    let nLive = 0;
    let c1 = 0;
    let c2 = 0;
    for (const v of nbrs) {
      if (v === 1 || v === 2) nLive += 1;
      if (v === 1) c1 += 1;
      if (v === 2) c2 += 1;
    }
    const state = grid.get(coord);
    if (state !== 0) {
      return includes(this.survival, nLive) ? state : 0;
    }
    if (includes(this.birth, nLive)) {
      return c1 > c2 ? 1 : c2 > c1 ? 2 : 0;
    }
    return 0;
  }
}

export class StochasticFireRule implements Rule {
  kind = "stochastic_fire";
  offsets: number[][];
  private growth: number;
  private lightning: number;

  constructor(params: { growth?: number; lightning?: number }, offsets: number[][]) {
    this.offsets = offsets;
    this.growth = params.growth ?? 0.01;
    this.lightning = params.lightning ?? 0.0005;
  }

  beginGeneration(grid: Grid, ctx: EvalContext): void {
    const n = grid.cellCount;
    const rng = ctx.rng;
    const r1 = new Array<number>(n);
    const r2 = new Array<number>(n);
    for (let i = 0; i < n; i++) r1[i] = rng.random();
    for (let i = 0; i < n; i++) r2[i] = rng.random();
    ctx.r1 = r1;
    ctx.r2 = r2;
  }

  stepSync(grid: Grid, ctx: EvalContext): Grid {
    const out = grid.clone();
    const n = grid.cellCount;
    const r1 = ctx.r1 as number[];
    const r2 = ctx.r2 as number[];
    const offsets = this.offsets;
    for (let i = 0; i < n; i++) {
      const coord = coordAt(grid.shape, i);
      const state = grid.get(coord);
      const nbrs = neighborValues(grid, coord, offsets, grid.boundary, grid.background);
      let next: number;
      if (state === 2) next = 0;
      else if (state === 1) {
        next = anyEqual(nbrs, 2) || r1[i] < this.lightning ? 2 : 1;
      } else {
        next = r2[i] < this.growth ? 1 : 0;
      }
      out.set(coord, next);
    }
    return out;
  }

  cellValue(grid: Grid, coord: number[], _rng: Mulberry32, ctx: EvalContext): number {
    const nbrs = neighborValues(grid, coord, this.offsets, grid.boundary, grid.background);
    const state = grid.get(coord);
    const i = ctx.i as number;
    if (state === 2) return 0;
    if (state === 1) {
      if (anyEqual(nbrs, 2)) return 2;
      return (ctx.r1 as number[])[i] < this.lightning ? 2 : 1;
    }
    return (ctx.r2 as number[])[i] < this.growth ? 1 : 0;
  }
}

export class ExcitableRule implements Rule {
  kind = "excitable";
  offsets: number[][];
  private threshold: number;
  private states: number;

  constructor(params: { threshold?: number }, states: number, offsets: number[][]) {
    this.offsets = offsets;
    this.threshold = params.threshold ?? 2;
    this.states = states;
  }

  stepSync(grid: Grid, ctx: EvalContext): Grid {
    void ctx;
    const out = grid.clone();
    const n = grid.cellCount;
    const last = this.states - 1;
    for (let i = 0; i < n; i++) {
      const coord = coordAt(grid.shape, i);
      const state = grid.get(coord);
      const nbrs = neighborValues(grid, coord, this.offsets, grid.boundary, grid.background);
      let next: number;
      if (state === 0) {
        next = countEqual(nbrs, 1) >= this.threshold ? 1 : 0;
      } else if (state === last) {
        next = 0;
      } else {
        next = state + 1;
      }
      out.set(coord, next);
    }
    return out;
  }

  cellValue(grid: Grid, coord: number[], rng: Mulberry32, ctx: EvalContext): number {
    void grid;
    void rng;
    void ctx;
    const nbrs = neighborValues(grid, coord, this.offsets, grid.boundary, grid.background);
    const state = grid.get(coord);
    if (state === 0) {
      return countEqual(nbrs, 1) >= this.threshold ? 1 : 0;
    }
    if (state === this.states - 1) return 0;
    return state + 1;
  }
}

export class EpidemicRule implements Rule {
  kind = "epidemic";
  offsets: number[][];
  private beta: number;
  private gamma: number;

  constructor(params: { beta?: number; gamma?: number }, offsets: number[][]) {
    this.offsets = offsets;
    this.beta = params.beta ?? 0.3;
    this.gamma = params.gamma ?? 0.1;
  }

  beginGeneration(grid: Grid, ctx: EvalContext): void {
    const n = grid.cellCount;
    const rng = ctx.rng;
    const r1 = new Array<number>(n);
    const r2 = new Array<number>(n);
    for (let i = 0; i < n; i++) r1[i] = rng.random();
    for (let i = 0; i < n; i++) r2[i] = rng.random();
    ctx.r1 = r1;
    ctx.r2 = r2;
  }

  stepSync(grid: Grid, ctx: EvalContext): Grid {
    const out = grid.clone();
    const n = grid.cellCount;
    const r1 = ctx.r1 as number[];
    const r2 = ctx.r2 as number[];
    const offsets = this.offsets;
    for (let i = 0; i < n; i++) {
      const coord = coordAt(grid.shape, i);
      const state = grid.get(coord);
      const nbrs = neighborValues(grid, coord, offsets, grid.boundary, grid.background);
      let next: number;
      if (state === 1) {
        next = r1[i] < this.gamma ? 2 : 1;
      } else if (state === 0) {
        let k = 0;
        for (const v of nbrs) if (v === 1) k += 1;
        const p = 1 - Math.pow(1 - this.beta, k);
        next = r2[i] < p ? 1 : 0;
      } else {
        next = state;
      }
      out.set(coord, next);
    }
    return out;
  }

  cellValue(grid: Grid, coord: number[], _rng: Mulberry32, ctx: EvalContext): number {
    const nbrs = neighborValues(grid, coord, this.offsets, grid.boundary, grid.background);
    const state = grid.get(coord);
    const i = ctx.i as number;
    if (state === 1) {
      return (ctx.r1 as number[])[i] < this.gamma ? 2 : 1;
    }
    if (state === 0) {
      let k = 0;
      for (const v of nbrs) if (v === 1) k += 1;
      const p = 1 - Math.pow(1 - this.beta, k);
      return (ctx.r2 as number[])[i] < p ? 1 : 0;
    }
    return state;
  }
}

export class VegetationRule implements Rule {
  kind = "vegetation";
  offsets: number[][];
  private growth: number;
  private mortality: number;
  private spread: number;

  constructor(
    params: { growth?: number; mortality?: number; spread?: number },
    offsets: number[][],
  ) {
    this.offsets = offsets;
    this.growth = params.growth ?? 0.02;
    this.mortality = params.mortality ?? 0.005;
    this.spread = params.spread ?? 0.05;
  }

  beginGeneration(grid: Grid, ctx: EvalContext): void {
    const n = grid.cellCount;
    const rng = ctx.rng;
    const r1 = new Array<number>(n);
    const r2 = new Array<number>(n);
    const r3 = new Array<number>(n);
    for (let i = 0; i < n; i++) r1[i] = rng.random();
    for (let i = 0; i < n; i++) r2[i] = rng.random();
    for (let i = 0; i < n; i++) r3[i] = rng.random();
    ctx.r1 = r1;
    ctx.r2 = r2;
    ctx.r3 = r3;
  }

  stepSync(grid: Grid, ctx: EvalContext): Grid {
    const out = grid.clone();
    const n = grid.cellCount;
    const r1 = ctx.r1 as number[];
    const r2 = ctx.r2 as number[];
    const r3 = ctx.r3 as number[];
    const offsets = this.offsets;
    for (let i = 0; i < n; i++) {
      const coord = coordAt(grid.shape, i);
      const state = grid.get(coord);
      const nbrs = neighborValues(grid, coord, offsets, grid.boundary, grid.background);
      let next: number;
      if (state === 1) {
        next = r1[i] < this.mortality ? 0 : 1;
      } else {
        const near = anyEqual(nbrs, 1);
        next = r2[i] < this.growth || (r3[i] < this.spread && near) ? 1 : 0;
      }
      out.set(coord, next);
    }
    return out;
  }

  cellValue(grid: Grid, coord: number[], _rng: Mulberry32, ctx: EvalContext): number {
    const nbrs = neighborValues(grid, coord, this.offsets, grid.boundary, grid.background);
    const state = grid.get(coord);
    const i = ctx.i as number;
    if (state === 1) {
      return (ctx.r1 as number[])[i] < this.mortality ? 0 : 1;
    }
    if ((ctx.r2 as number[])[i] < this.growth) return 1;
    return (ctx.r3 as number[])[i] < this.spread && anyEqual(nbrs, 1) ? 1 : 0;
  }
}

export class ContinuousRule implements Rule {
  kind = "continuous";
  offsets: number[][];
  private radius: number;
  private mu: number;
  private sigma: number;
  private dt: number;
  private kernel: { weights: number[]; offsets: number[][] } | null = null;

  constructor(
    params: { radius?: number; mu?: number; sigma?: number; dt?: number },
    offsets: number[][],
  ) {
    this.offsets = offsets;
    this.radius = params.radius ?? 13;
    this.mu = params.mu ?? 0.15;
    this.sigma = params.sigma ?? 0.017;
    this.dt = params.dt ?? 0.1;
  }

  private computeKernel(): { weights: number[]; offsets: number[][] } {
    const weights: number[] = [];
    for (const off of this.offsets) {
      const r = Math.sqrt(
        (off[0] ?? 0) * (off[0] ?? 0) + (off[1] ?? 0) * (off[1] ?? 0) + (off[2] ?? 0) * (off[2] ?? 0),
      );
      let w = 0;
      if (r <= this.radius) {
        const x = (r - this.radius) / (this.radius / 2);
        w = Math.exp(-0.5 * x * x);
      }
      weights.push(w);
    }
    let sum = 0;
    for (const w of weights) sum += w;
    if (sum <= 0) {
      throw new SpecError("bad_rule", "degenerate kernel", "rule.radius");
    }
    const norm = weights.map((w) => w / sum);
    return { weights: norm, offsets: this.offsets };
  }

  stepSync(grid: Grid, ctx: EvalContext): Grid {
    void ctx;
    const out = grid.clone();
    const n = grid.cellCount;
    const kernel = (this.kernel ??= this.computeKernel());
    const offsets = kernel.offsets;
    const weights = kernel.weights;
    const shape = grid.shape;
    const src = grid.data;
    const dst = out.data;
    for (let i = 0; i < n; i++) {
      const coord = coordAt(shape, i);
      let u = 0;
      for (let k = 0; k < weights.length; k++) {
        const w = weights[k];
        if (w === 0) continue;
        const off = offsets[k];
        const v = readNeighbor(grid, coord, off);
        // Dead boundaries pad with `background`, so a missing neighbour still
        // contributes w * background (matching Python's constant pad).
        u += w * (v === null ? grid.background : v);
      }
      const g = 2 * Math.exp(-0.5 * ((u - this.mu) / this.sigma) ** 2) - 1;
      const raw = (src[i] as number) + this.dt * g;
      const clipped = raw < 0 ? 0 : raw > 1 ? 1 : raw;
      dst[i] = clipped;
    }
    return out;
  }

  cellValue(grid: Grid, coord: number[], rng: Mulberry32, ctx: EvalContext): number {
    void grid;
    void coord;
    void rng;
    void ctx;
    throw new Error("continuous rules support synchronous updates only");
  }
}

export class ExpressionRule implements Rule {
  kind = "expression";
  offsets: number[][];
  private fn: (env: ExpressionEnv) => number;
  private states: number;

  constructor(source: string, states: number, offsets: number[][]) {
    this.states = states;
    this.offsets = offsets;
    this.fn = compileExpression(source);
  }

  stepSync(grid: Grid, ctx: EvalContext): Grid {
    const out = grid.clone();
    const n = grid.cellCount;
    const offsets = this.offsets;
    for (let i = 0; i < n; i++) {
      const coord = coordAt(grid.shape, i);
      const state = grid.get(coord);
      const nbrs = neighborValues(grid, coord, offsets, grid.boundary, grid.background);
      let nCount = 0;
      let tSum = 0;
      for (const v of nbrs) {
        if (v === 1) nCount += 1;
        tSum += v;
      }
      const env: ExpressionEnv = {
        s: state,
        n: nCount,
        t: tSum,
        x: coord[coord.length - 1],
        y: coord.length >= 2 ? coord[coord.length - 2] : 0,
        z: coord.length >= 3 ? coord[0] : 0,
        g: ctx.generation,
        r: ctx.rng.random(),
        pi: Math.PI,
        e: Math.E,
      };
      const v = this.fn(env);
      let next = Math.floor(v + 0.5);
      if (next < 0) next = 0;
      if (next > this.states - 1) next = this.states - 1;
      out.set(coord, next);
    }
    return out;
  }

  cellValue(grid: Grid, coord: number[], rng: Mulberry32, ctx: EvalContext): number {
    void grid;
    void ctx;
    const nbrs = neighborValues(grid, coord, this.offsets, grid.boundary, grid.background);
    let nCount = 0;
    let tSum = 0;
    for (const v of nbrs) {
      if (v === 1) nCount += 1;
      tSum += v;
    }
    const env: ExpressionEnv = {
      s: grid.get(coord),
      n: nCount,
      t: tSum,
      x: coord[coord.length - 1],
      y: coord.length >= 2 ? coord[coord.length - 2] : 0,
      z: coord.length >= 3 ? coord[0] : 0,
      g: ctx.generation,
      r: rng.random(),
      pi: Math.PI,
      e: Math.E,
    };
    const v = this.fn(env);
    let next = Math.floor(v + 0.5);
    if (next < 0) next = 0;
    if (next > this.states - 1) next = this.states - 1;
    return next;
  }
}

export function buildRule(ruleSpec: RuleSpec, states: number, offsets: number[][]): Rule {
  const kind = ruleSpec.type;
  const p = ruleSpec as unknown as Record<string, unknown>;
  switch (kind) {
    case "life": {
      if (states !== 2) {
        throw new SpecError("bad_rule", "life rule requires exactly 2 states", "states");
      }
      const rule = new LifeRule(
        { birth: p.birth as number[] | undefined, survival: p.survival as number[] | undefined },
        offsets,
      );
      return rule;
    }
    case "generations": {
      if (states < 3) {
        throw new SpecError("bad_rule", "generations rule requires >= 3 states", "states");
      }
      const rule = new GenerationsRule(
        { birth: p.birth as number[] | undefined, survival: p.survival as number[] | undefined },
        states,
        offsets,
      );
      return rule;
    }
    case "elementary": {
      const code = (p.code as number) ?? 30;
      if (!Number.isInteger(code) || code < 0 || code > 255) {
        throw new SpecError(
          "bad_rule",
          `elementary code ${String(code)} outside 0..255`,
          "rule.code",
        );
      }
      if (
        offsets.length !== 2 ||
        (offsets[0] as number[]).join(",") !== "-1" ||
        (offsets[1] as number[]).join(",") !== "1"
      ) {
        throw new SpecError(
          "bad_rule",
          "elementary rule requires offsets exactly [(-1,), (1,)]",
          "neighborhood",
        );
      }
      const rule = new ElementaryRule(code, offsets);
      return rule;
    }
    case "totalistic": {
      const rule = new TotalisticRule(
        { include_center: p.include_center as boolean | undefined, table: (p.table as number[]) ?? [] },
        states,
        offsets,
      );
      return rule;
    }
    case "cyclic": {
      const threshold = (p.threshold as number) ?? 1;
      if (!Number.isInteger(threshold) || threshold < 1) {
        throw new SpecError(
          "bad_rule",
          `cyclic threshold ${String(threshold)} must be an int >= 1`,
          "rule.threshold",
        );
      }
      const rule = new CyclicRule({ threshold }, states, offsets);
      return rule;
    }
    case "majority": {
      const rule = new MajorityRule(states, offsets);
      return rule;
    }
    case "immigration": {
      if (states !== 3) {
        throw new SpecError("bad_rule", "immigration rule requires exactly 3 states", "states");
      }
      const rule = new ImmigrationRule(
        { birth: p.birth as number[] | undefined, survival: p.survival as number[] | undefined },
        offsets,
      );
      return rule;
    }
    case "stochastic_fire": {
      if (states !== 3) {
        throw new SpecError("bad_rule", "stochastic_fire requires exactly 3 states", "states");
      }
      const rule = new StochasticFireRule(
        { growth: p.growth as number | undefined, lightning: p.lightning as number | undefined },
        offsets,
      );
      return rule;
    }
    case "excitable": {
      if (states < 3) {
        throw new SpecError("bad_rule", "excitable rule requires >= 3 states", "states");
      }
      const rule = new ExcitableRule({ threshold: p.threshold as number | undefined }, states, offsets);
      return rule;
    }
    case "epidemic": {
      if (states !== 3) {
        throw new SpecError("bad_rule", "epidemic requires exactly 3 states", "states");
      }
      const rule = new EpidemicRule(
        { beta: p.beta as number | undefined, gamma: p.gamma as number | undefined },
        offsets,
      );
      return rule;
    }
    case "vegetation": {
      if (states !== 2) {
        throw new SpecError("bad_rule", "vegetation requires exactly 2 states", "states");
      }
      const rule = new VegetationRule(
        { growth: p.growth as number | undefined, mortality: p.mortality as number | undefined, spread: p.spread as number | undefined },
        offsets,
      );
      return rule;
    }
    case "continuous": {
      const sigma = (p.sigma as number) ?? 0.017;
      if (typeof sigma !== "number" || !Number.isFinite(sigma) || sigma <= 0) {
        throw new SpecError("bad_rule", `sigma ${String(sigma)} must be > 0`, "rule.sigma");
      }
      const rule = new ContinuousRule(
        { radius: p.radius as number | undefined, mu: p.mu as number | undefined, sigma, dt: p.dt as number | undefined },
        offsets,
      );
      return rule;
    }
    case "expression": {
      const rule = new ExpressionRule(String(p.source ?? p.expression ?? ""), states, offsets);
      return rule;
    }
    default:
      throw new SpecError("bad_rule", `unknown rule type ${kind}`, "rule.type");
  }
}
