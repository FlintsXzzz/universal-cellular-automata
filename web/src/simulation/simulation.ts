import type {
  BoundaryType,
  Dtype,
  ModelSpec,
  Statistics,
} from "./types";
import { Mulberry32 } from "./rng";
import type { EvalContext } from "./types";
import { SpecError, Grid, coordAt, validateShape } from "./grid";
import { buildRule, type Rule } from "./rules";
import { validateModel, loadLibrary } from "./spec";
import { computeStatistics } from "./statistics";

export interface SimulationOptions {
  shape?: number[];
  seed?: number;
  initialize?: boolean;
  historyLimit?: number;
}

import beaconJson from "../patterns/beacon.json";
import blinkerJson from "../patterns/blinker.json";
import blockJson from "../patterns/block.json";
import gliderJson from "../patterns/glider.json";
import gosperJson from "../patterns/gosper_glider_gun.json";
import lwssJson from "../patterns/lwss.json";
import pulsarJson from "../patterns/pulsar.json";
import rPentominoJson from "../patterns/r_pentomino.json";
import toadJson from "../patterns/toad.json";

const PATTERNS: Record<string, { cells: number[][] }> = {
  beacon: beaconJson,
  blinker: blinkerJson,
  block: blockJson,
  glider: gliderJson,
  "gosper_glider_gun": gosperJson,
  lwss: lwssJson,
  pulsar: pulsarJson,
  r_pentomino: rPentominoJson,
  toad: toadJson,
};

function requireInt(
  v: unknown,
  code: string,
  message: string,
  path: string,
): number {
  if (typeof v !== "number" || !Number.isInteger(v)) {
    throw new SpecError(code, message, path);
  }
  return v;
}

/** Validate ingress states before any narrowing cast (SEMANTICS 9). */
function coerceStates(
  data: unknown,
  dtype: Dtype,
  states: number,
  path: string,
): number[] {
  if (!Array.isArray(data)) {
    throw new SpecError("bad_state", "state data must be a sequence", path);
  }
  const upper = states - 1;
  const out: number[] = new Array<number>(data.length);
  for (let i = 0; i < data.length; i++) {
    const v = data[i];
    if (typeof v !== "number" || !Number.isFinite(v)) {
      throw new SpecError("bad_state", "state values must be finite numbers", path);
    }
    if (dtype === "int32" && !Number.isInteger(v)) {
      throw new SpecError("bad_state", "state values must be integers", path);
    }
    if (v < 0 || v > upper) {
      throw new SpecError("bad_state", `state values must be in [0, ${upper}]`, path);
    }
    out[i] = dtype === "int32" ? Math.trunc(v) : v;
  }
  return out;
}

export class Simulation {
  model: ModelSpec;
  id: string;
  dimensions: 1 | 2 | 3;
  states: number;
  dtype: Dtype;
  spec: {
    shape: number[];
    boundary: BoundaryType;
    background: number;
    offsets: number[][];
  };
  rule: Rule;
  rng: Mulberry32;
  seed: number;
  generation: number;
  grid: Grid;
  history: Grid[];
  historyLimit: number;
  lastStepMs: number;
  private ctx: EvalContext;
  private initCfg: Record<string, unknown>;
  private resolvedShape: number[];

  constructor(model: string | ModelSpec, options: SimulationOptions = {}) {
    let resolved: ModelSpec;
    if (typeof model === "string") {
      const lib = loadLibrary();
      const found = lib[model];
      if (found === undefined) {
        throw new SpecError("unknown_model", `model ${model} not in library`, "model");
      }
      resolved = found;
    } else {
      resolved = validateModel(model);
    }
    this.model = resolved;
    this.id = this.model.id;
    this.dimensions = this.model.dimensions;
    this.states = this.model.states;
    this.dtype = this.model.dtype;

    let shape: number[];
    if (options.shape === undefined) {
      const ds = this.model.defaultSize;
      const shapeKeys: string[] =
        this.dimensions === 1
          ? ["width"]
          : this.dimensions === 2
            ? ["height", "width"]
            : ["depth", "height", "width"];
      if (ds === undefined) {
        throw new SpecError(
          "missing_shape",
          "no shape given and model has no defaultSize",
          "shape",
        );
      }
      const dsObj = ds as unknown as Record<string, number>;
      shape = shapeKeys.map((k) => Number(dsObj[k])).filter((v) => Number.isFinite(v));
    } else {
      shape = options.shape.slice();
    }
    this.resolvedShape = validateShape(shape, this.dimensions);

    this.spec = {
      shape: this.resolvedShape.slice(),
      boundary: this.model.boundary,
      background: this.model.background,
      offsets: this.model._offsets ?? [],
    };
    this.rule = buildRule(this.model.rule, this.model.states, this.spec.offsets);
    this.rng = new Mulberry32(options.seed ?? 0);
    this.seed = options.seed ?? 0;
    this.generation = 0;
    const n0 = this.resolvedShape.reduce((acc: number, v: number) => acc * v, 1);
    this.grid = new Grid(
      this.dtype === "float32" ? new Float32Array(n0) : new Int32Array(n0),
      this.spec.shape,
      this.dtype,
      this.spec.boundary,
      this.spec.background,
    );
    this.history = [];
    this.historyLimit = options.historyLimit ?? 64;
    this.lastStepMs = 0;
    this.ctx = { generation: 0, rng: this.rng };
    this.initCfg =
      this.model.initialization === undefined
        ? { type: "empty" }
        : { ...(this.model.initialization as unknown as Record<string, unknown>) };
    if (options.initialize ?? true) {
      this.reset();
    }
  }

  // ------------------------------------------------------------------ init
  initialize(cfg?: Record<string, unknown>): Simulation {
    const resolved = cfg === undefined ? { ...this.initCfg } : { ...cfg };
    const kind = (resolved.type as string) ?? "empty";
    const n = this.grid.cellCount;
    const g = new Grid(
      this.dtype === "float32" ? new Float32Array(n) : new Int32Array(n),
      this.spec.shape,
      this.dtype,
      this.spec.boundary,
      this.spec.background,
    );
    const place = (i: number, v: number) => g.set(coordAt(this.spec.shape, i), v);
    if (kind === "empty") {
      g.fill(this.spec.background);
    } else if (kind === "uniform") {
      const value = Number(resolved.value ?? 1);
      for (let i = 0; i < n; i++) place(i, value);
    } else if (kind === "random") {
      const density = Number(resolved.density ?? 0.3);
      const rng = this.rng;
      for (let i = 0; i < n; i++) {
        const r = rng.random();
        place(i, r < density ? 1 : 0);
      }
    } else if (kind === "random_states") {
      const density = Number(resolved.density ?? 1.0);
      const states = this.states;
      const rng = this.rng;
      const vals: number[] = new Array<number>(n);
      for (let i = 0; i < n; i++) {
        const r = rng.random();
        let v = Math.floor(r * states);
        if (v > states - 1) v = states - 1;
        vals[i] = v;
      }
      const keep: boolean[] = new Array<boolean>(n);
      if (density < 1.0) {
        for (let i = 0; i < n; i++) keep[i] = rng.random() < density;
      } else {
        // draw consumption is normative: no second pass when density is 1
        for (let i = 0; i < n; i++) keep[i] = true;
      }
      for (let i = 0; i < n; i++) {
        place(i, keep[i] ? vals[i] : 0);
      }
    } else if (kind === "noise") {
      if (this.dtype !== "float32") {
        throw new SpecError(
          "bad_init",
          "noise initialization requires a float32 model",
          "initialization",
        );
      }
      const amp = Number(resolved.amplitude ?? 0.5);
      const rng = this.rng;
      for (let i = 0; i < n; i++) {
        const v = rng.random() * amp;
        place(i, this.dtype === "float32" ? v : Math.round(v));
      }
    } else if (kind === "centered") {
      const w = Number(resolved.width ?? 1);
      const h = Number(resolved.height ?? w);
      const val = Number(resolved.value ?? 1);
      if (this.dimensions === 1) {
        const start = Math.floor((this.spec.shape[0] - w) / 2);
        const s = Math.max(0, start);
        for (let i = 0; i < w; i++) {
          const idx = s + i;
          if (idx >= 0 && idx < this.spec.shape[0]) place(idx, val);
        }
      } else if (this.dimensions === 2) {
        const y0 = Math.floor((this.spec.shape[0] - h) / 2);
        const x0 = Math.floor((this.spec.shape[1] - w) / 2);
        const sy = Math.max(0, y0);
        const sx = Math.max(0, x0);
        for (let y = sy; y < sy + h; y++) {
          for (let x = sx; x < sx + w; x++) {
            if (y < this.spec.shape[0] && x < this.spec.shape[1]) g.set([y, x], val);
          }
        }
      } else {
        throw new SpecError(
          "bad_init",
          "3D centered initialization is not defined by the contract",
          "initialization",
        );
      }
    } else if (kind === "pattern") {
      if (this.dimensions !== 2) {
        throw new SpecError(
          "bad_init",
          "pattern initialization is 2D only",
          "initialization",
        );
      }
      const name = resolved.name as string;
      const pat = PATTERNS[name];
      if (pat === undefined) {
        throw new SpecError("bad_init", `unknown pattern ${name}`, "initialization.name");
      }
      const ox = Number(resolved.x ?? 0);
      const oy = Number(resolved.y ?? 0);
      const val = Number(resolved.value ?? 1);
      const shape = this.spec.shape;
      for (const cell of pat.cells) {
        const cx = Number(cell[0]);
        const cy = Number(cell[1]);
        const x = ox + cx;
        const y = oy + cy;
        if (y >= 0 && y < shape[0] && x >= 0 && x < shape[1]) {
          g.set([y, x], val);
        }
      }
    } else if (kind === "from_array") {
      const data = resolved.data;
      if (data === undefined || data === null) {
        throw new SpecError("bad_init", "from_array requires data", "initialization.data");
      }
      const vals = coerceStates(data, this.dtype, this.states, "initialization.data");
      if (vals.length !== n) {
        throw new SpecError(
          "bad_init",
          `data length ${vals.length} != cell count ${n}`,
          "initialization.data",
        );
      }
      for (let i = 0; i < n; i++) place(i, vals[i] as number);
    } else {
      throw new SpecError(
        "bad_init",
        `unknown initialization type ${kind}`,
        "initialization.type",
      );
    }
    this.grid = g;
    this.generation = 0;
    this.history = [];
    return this;
  }

  reset(): Simulation {
    return this.initialize();
  }

  clear(): Simulation {
    this.grid = new Grid(
      this.dtype === "float32" ? new Float32Array(this.grid.cellCount) : new Int32Array(this.grid.cellCount),
      this.spec.shape,
      this.dtype,
      this.spec.boundary,
      this.spec.background,
    );
    this.grid.fill(this.spec.background);
    this.generation = 0;
    this.history = [];
    return this;
  }

  randomize(density: number = 0.3): Simulation {
    return this.initialize({ type: "random", density });
  }

  // ------------------------------------------------------------------ step
  step(n: number = 1): Simulation {
    const steps = Math.max(0, Math.trunc(n));
    for (let i = 0; i < steps; i++) {
      const t0 = performance.now();
      this.pushHistory();
      this.ctx.generation = this.generation;
      this.rule.beginGeneration?.(this.grid, this.ctx);
      if (this.model.update === "synchronous") {
        this.grid = this.rule.stepSync(this.grid, this.ctx);
      } else if (this.model.update === "sequential") {
        this.grid = this._stepCellwise(null);
      } else {
        this.grid = this._stepCellwise("random");
      }
      this.generation += 1;
      this.lastStepMs = performance.now() - t0;
    }
    return this;
  }

  private pushHistory(): void {
    if (this.historyLimit <= 0) return;
    // Cap retained frames by bytes as well as by count so a maximum-size grid
    // cannot pin gigabytes of history.
    const budgetFrames = Math.floor(
      (256 * 1024 * 1024) / Math.max(1, this.grid.data.byteLength),
    );
    const limit = Math.min(this.historyLimit, budgetFrames);
    if (limit <= 0) return;
    this.history.push(this.grid.clone());
    while (this.history.length > limit) {
      this.history.shift();
    }
  }

  canStepBack(): boolean {
    return this.history.length > 0;
  }

  /** Record the current grid in history before an out-of-band edit. */
  snapshot(): void {
    this.pushHistory();
  }

  stepBack(): Simulation {
    if (this.history.length === 0) {
      throw new SpecError("no_history", "no previous generation available", "history");
    }
    this.grid = this.history.pop() as Grid;
    this.generation = Math.max(0, this.generation - 1);
    return this;
  }

  private _stepCellwise(order: "random" | null): Grid {
    const work = this.grid.clone();
    const n = this.grid.cellCount;
    let perm: number[];
    if (order === "random") {
      perm = this.rng.permutation(n);
    } else {
      perm = new Array<number>(n);
      for (let i = 0; i < n; i++) perm[i] = i;
    }
    for (const idx of perm) {
      const coord = coordAt(this.spec.shape, idx);
      this.ctx.i = idx;
      const next = this.rule.cellValue(work, coord, this.rng, this.ctx);
      work.set(coord, next);
    }
    return work;
  }

  // ------------------------------------------------------------------ stats
  statistics(): Statistics {
    const st = computeStatistics(this.grid, this.states, this.dtype, this.generation);
    st.durationMs = this.lastStepMs;
    return st;
  }

  toDict(): {
    model: string;
    shape: number[];
    dtype: string;
    generation: number;
    seed: number;
    rngState: number;
    data: number[];
  } {
    const data: number[] = new Array<number>(this.grid.data.length);
    for (let i = 0; i < this.grid.data.length; i++) {
      const v = this.grid.data[i] as number;
      data[i] = this.dtype === "float32" ? Math.round(v * 1e6) / 1e6 : Math.round(v);
    }
    return {
      model: this.id,
      shape: this.spec.shape.slice(),
      dtype: this.dtype,
      generation: this.generation,
      seed: this.seed,
      rngState: this.rng.getState(),
      data,
    };
  }

  static fromDict(
    payload: {
      model?: string;
      shape: number[];
      dtype?: string;
      generation?: number;
      seed?: number;
      rngState?: number;
      data: number[];
    },
    model?: string | ModelSpec,
  ): Simulation {
    // Presence-based (not `typeof`): a non-integer value must be rejected,
    // while an absent/undefined field falls back to the default.
    const seed =
      payload.seed === undefined
        ? 0
        : requireInt(payload.seed, "bad_seed", "seed must be an int", "seed");
    // The payload supplies the grid, so do not initialise (that would consume
    // PRNG draws and break restoration). `rngState` wins over `seed`.
    const sim = new Simulation(model ?? payload.model ?? "game_of_life", {
      shape: payload.shape,
      initialize: false,
      seed,
    });
    if (payload.rngState !== undefined) {
      const state = requireInt(
        payload.rngState,
        "bad_rng_state",
        "rngState must be an int",
        "rngState",
      );
      sim.rng.setState(state);
    }
    // Branch on the model's dtype, never the caller-supplied payload dtype.
    const vals = coerceStates(payload.data, sim.dtype, sim.states, "data");
    if (vals.length !== sim.grid.cellCount) {
      throw new SpecError("bad_state", "state length mismatch", "data");
    }
    const arr = sim.grid.data;
    for (let i = 0; i < arr.length; i++) arr[i] = vals[i] as number;
    const generation =
      payload.generation === undefined
        ? 0
        : requireInt(
            payload.generation,
            "bad_generation",
            "generation must be an int",
            "generation",
          );
    if (generation < 0) {
      throw new SpecError(
        "bad_generation",
        "generation must be non-negative",
        "generation",
      );
    }
    sim.generation = generation;
    return sim;
  }
}
