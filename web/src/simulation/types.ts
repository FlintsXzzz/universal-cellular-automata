import type { Mulberry32 } from "./rng";

export type Dimensions = 1 | 2 | 3;

export type BoundaryType = "periodic" | "dead" | "reflective" | "clamp";

export type UpdateMode = "synchronous" | "sequential" | "random";

export type Dtype = "int32" | "float32";

export type NeighborhoodType = "moore" | "von_neumann" | "custom";

export interface NeighborhoodSpec {
  type: NeighborhoodType;
  radius?: number;
  offsets?: number[][];
}

export interface LifeRuleSpec {
  type: "life";
  birth?: number[];
  survival?: number[];
}

export interface GenerationsRuleSpec {
  type: "generations";
  birth?: number[];
  survival?: number[];
}

export interface ElementaryRuleSpec {
  type: "elementary";
  code?: number;
}

export interface TotalisticRuleSpec {
  type: "totalistic";
  include_center?: boolean;
  table: number[];
}

export interface CyclicRuleSpec {
  type: "cyclic";
  threshold?: number;
}

export interface MajorityRuleSpec {
  type: "majority";
}

export interface ImmigrationRuleSpec {
  type: "immigration";
  birth?: number[];
  survival?: number[];
}

export interface StochasticFireRuleSpec {
  type: "stochastic_fire";
  growth?: number;
  lightning?: number;
}

export interface ExcitableRuleSpec {
  type: "excitable";
  threshold?: number;
}

export interface EpidemicRuleSpec {
  type: "epidemic";
  beta?: number;
  gamma?: number;
}

export interface VegetationRuleSpec {
  type: "vegetation";
  growth?: number;
  mortality?: number;
  spread?: number;
}

export interface ContinuousRuleSpec {
  type: "continuous";
  variant?: string;
  radius?: number;
  mu?: number;
  sigma?: number;
  dt?: number;
}

export interface ExpressionRuleSpec {
  type: "expression";
  source: string;
}

export type RuleSpec =
  | LifeRuleSpec
  | GenerationsRuleSpec
  | ElementaryRuleSpec
  | TotalisticRuleSpec
  | CyclicRuleSpec
  | MajorityRuleSpec
  | ImmigrationRuleSpec
  | StochasticFireRuleSpec
  | ExcitableRuleSpec
  | EpidemicRuleSpec
  | VegetationRuleSpec
  | ContinuousRuleSpec
  | ExpressionRuleSpec;

export interface InitializationSpec {
  type: string;
  [key: string]: unknown;
}

export interface ModelSpec {
  id: string;
  name: string;
  dimensions: Dimensions;
  states: number;
  dtype: Dtype;
  neighborhood: NeighborhoodSpec;
  boundary: BoundaryType;
  background: number;
  update: UpdateMode;
  rule: RuleSpec;
  category?: string;
  description?: string;
  initialization?: InitializationSpec;
  parameters?: Record<string, number>;
  defaultSize?: { width?: number; height?: number; depth?: number };
  /** Normalised, sorted, deduplicated neighbor offsets produced by validation. */
  _offsets?: number[][];
}

export interface Frame {
  shape: number[];
  dtype: Dtype;
  data: number[];
}

export interface Statistics {
  generation: number;
  population: number;
  density: number;
  stateCounts: number[];
  entropy: number;
  durationMs: number;
}

export interface EvalContext {
  generation: number;
  rng: Mulberry32;
  /** Row-major flat index of the cell currently being evaluated (cell-wise). */
  i?: number;
  /** Per-generation random arrays for stochastic rules (see Rule.beginGeneration). */
  r1?: number[];
  r2?: number[];
  r3?: number[];
}
