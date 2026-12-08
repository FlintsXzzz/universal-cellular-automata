import gameOfLifeJson from "../models/game_of_life.json";
import highlifeJson from "../models/highlife.json";
import seedsJson from "../models/seeds.json";
import dayAndNightJson from "../models/day_and_night.json";
import briansBrainJson from "../models/brians_brain.json";
import starWarsJson from "../models/star_wars.json";
import immigrationJson from "../models/immigration.json";
import rule30Json from "../models/rule30.json";
import rule90Json from "../models/rule90.json";
import rule110Json from "../models/rule110.json";
import rule184Json from "../models/rule184.json";
import cyclicJson from "../models/cyclic.json";
import forestFireJson from "../models/forest_fire.json";
import majorityJson from "../models/majority.json";
import excitableMediaJson from "../models/excitable_media.json";
import totalisticDemoJson from "../models/totalistic_demo.json";
import epidemicSirJson from "../models/epidemic_sir.json";
import rockPaperScissorsJson from "../models/rock_paper_scissors.json";
import vegetationJson from "../models/vegetation.json";
import leniaJson from "../models/lenia.json";
import type {
  BoundaryType,
  Dtype,
  Dimensions,
  InitializationSpec,
  ModelSpec,
  NeighborhoodSpec,
  RuleSpec,
  UpdateMode,
} from "./types";
import { SpecError } from "./errors";
import { expandOffsets } from "./neighborhood";
import { validateShape } from "./shape";
import { compileExpression } from "./expression";

export const ALLOWED_BOUNDARY: readonly string[] = [
  "periodic",
  "dead",
  "reflective",
  "clamp",
];
export const ALLOWED_UPDATE: readonly string[] = [
  "synchronous",
  "sequential",
  "random",
];
export const ALLOWED_DTYPE: readonly string[] = ["int32", "float32"];

const ALLOWED_CATEGORY = new Set([
  "classical",
  "elementary",
  "complex",
  "continuous",
  "scientific",
  "custom",
]);
const ALLOWED_MODEL_KEYS = new Set([
  "id",
  "name",
  "category",
  "description",
  "reference",
  "dimensions",
  "states",
  "dtype",
  "neighborhood",
  "boundary",
  "background",
  "update",
  "rule",
  "initialization",
  "parameters",
  "defaultSize",
]);
const ALLOWED_NEIGHBORHOOD_KEYS = new Set(["type", "radius", "offsets"]);
const ID_RE = /^[a-z0-9_]+$/;

export const KNOWN_RULE_TYPES: readonly string[] = [
  "life",
  "generations",
  "elementary",
  "totalistic",
  "cyclic",
  "majority",
  "immigration",
  "stochastic_fire",
  "excitable",
  "epidemic",
  "vegetation",
  "continuous",
  "expression",
];

function requireField(
  obj: Record<string, unknown>,
  key: string,
  path: string,
): unknown {
  if (!(key in obj)) {
    throw new SpecError(
      "missing_field",
      `required field '${key}' is missing`,
      path || key,
    );
  }
  return obj[key];
}

function requireNonEmptyString(
  obj: Record<string, unknown>,
  key: string,
  path: string,
): string {
  const v = requireField(obj, key, path);
  if (typeof v !== "string" || v.length === 0) {
    throw new SpecError("bad_model", `${key} must be a non-empty string`, path);
  }
  return v;
}

function requireIntInRange(
  obj: Record<string, unknown>,
  key: string,
  min: number,
  max: number,
): number {
  const v = requireField(obj, key, key);
  if (typeof v !== "number" || !Number.isInteger(v) || v < min || v > max) {
    throw new SpecError(
      "bad_model",
      `${key} must be an int in ${min}..${max}, got ${String(v)}`,
      key,
    );
  }
  return v;
}

function isPlainObject(v: unknown): v is Record<string, unknown> {
  return typeof v === "object" && v !== null && !Array.isArray(v);
}

function checkRuleStates(ruleType: string, states: number): void {
  if (ruleType === "life" && states !== 2) {
    throw new SpecError("bad_model", "life rule requires states == 2", "states");
  }
  if (ruleType === "generations" && states < 3) {
    throw new SpecError("bad_model", "generations rule requires states >= 3", "states");
  }
  if (
    (ruleType === "immigration" ||
      ruleType === "stochastic_fire" ||
      ruleType === "epidemic") &&
    states !== 3
  ) {
    throw new SpecError(
      "bad_model",
      `${ruleType} rule requires states == 3`,
      "states",
    );
  }
  if (ruleType === "vegetation" && states !== 2) {
    throw new SpecError("bad_model", "vegetation rule requires states == 2", "states");
  }
  if (ruleType === "excitable" && states < 3) {
    throw new SpecError("bad_model", "excitable rule requires states >= 3", "states");
  }
}

function checkElementaryRule(
  ruleType: string,
  rule: Record<string, unknown>,
  dimensions: Dimensions,
  states: number,
  offsets: number[][],
): void {
  if (ruleType !== "elementary") return;
  if (dimensions !== 1 || states !== 2) {
    throw new SpecError(
      "bad_model",
      "elementary rule requires dimensions == 1 and states == 2",
      "rule",
    );
  }
  if (
    offsets.length !== 2 ||
    (offsets[0] as number[]).join(",") !== "-1" ||
    (offsets[1] as number[]).join(",") !== "1"
  ) {
    throw new SpecError(
      "bad_neighborhood",
      "elementary rule requires offsets exactly [(-1,), (1,)]",
      "neighborhood.offsets",
    );
  }
  const code = rule.code === undefined ? 30 : rule.code;
  if (typeof code !== "number" || !Number.isInteger(code) || code < 0 || code > 255) {
    throw new SpecError(
      "bad_rule",
      `elementary code ${String(code)} outside 0..255`,
      "rule.code",
    );
  }
}

function checkCyclicRule(ruleType: string, rule: Record<string, unknown>): void {
  if (ruleType !== "cyclic") return;
  const threshold = rule.threshold === undefined ? 1 : rule.threshold;
  if (
    typeof threshold !== "number" ||
    !Number.isInteger(threshold) ||
    threshold < 1
  ) {
    throw new SpecError(
      "bad_rule",
      `cyclic threshold ${String(threshold)} must be an int >= 1`,
      "rule.threshold",
    );
  }
}

function checkContinuousRule(
  ruleType: string,
  rule: Record<string, unknown>,
  dtype: Dtype,
  update: UpdateMode,
  offsets: number[][],
  dimensions: Dimensions,
): void {
  if (ruleType !== "continuous") return;
  if (dtype !== "float32") {
    throw new SpecError("bad_model", "continuous rule requires dtype float32", "dtype");
  }
  if (update !== "synchronous") {
    throw new SpecError(
      "bad_model",
      "continuous rule requires synchronous update",
      "update",
    );
  }
  const sigma = rule.sigma === undefined ? 0.017 : rule.sigma;
  if (typeof sigma !== "number" || !Number.isFinite(sigma) || sigma <= 0) {
    throw new SpecError("bad_rule", `sigma ${String(sigma)} must be > 0`, "rule.sigma");
  }
  const kernelRadius = rule.radius === undefined ? 13 : rule.radius;
  if (
    typeof kernelRadius !== "number" ||
    !Number.isFinite(kernelRadius) ||
    kernelRadius <= 0 ||
    kernelRadius > 64
  ) {
    throw new SpecError(
      "bad_rule",
      `continuous radius ${String(kernelRadius)} must be in (0, 64]`,
      "rule.radius",
    );
  }
  // The kernel is sampled on the model's neighbourhood offsets (§5.10), so
  // the neighbourhood must cover the whole Euclidean ball |d| <= R.
  const present = new Set(offsets.map((o) => o.join(",")));
  const reach = Math.ceil(kernelRadius);
  const findMissing = (prefix: number[]): number[] | null => {
    if (prefix.length === dimensions) {
      if (prefix.every((v) => v === 0)) return null;
      const norm = Math.sqrt(prefix.reduce((s, v) => s + v * v, 0));
      if (norm <= kernelRadius && !present.has(prefix.join(","))) return prefix;
      return null;
    }
    for (let v = -reach; v <= reach; v++) {
      const hit = findMissing([...prefix, v]);
      if (hit) return hit;
    }
    return null;
  };
  const missing = findMissing([]);
  if (missing) {
    throw new SpecError(
      "bad_rule",
      `continuous kernel requires the neighbourhood to cover every |d| <= ${kernelRadius}; missing ${JSON.stringify(missing)}`,
      "neighborhood",
    );
  }
}

function checkDtypeForRule(ruleType: string, dtype: Dtype): void {
  if (ruleType !== "continuous" && dtype !== "int32") {
    throw new SpecError("bad_model", `${ruleType} rule requires dtype int32`, "dtype");
  }
}

function checkTotalisticRule(
  ruleType: string,
  rule: Record<string, unknown>,
  states: number,
  offsets: number[][],
): void {
  if (ruleType !== "totalistic") return;
  const table = rule.table;
  if (!Array.isArray(table) || table.length === 0) {
    throw new SpecError("bad_rule", "totalistic rule requires a table", "rule.table");
  }
  for (const v of table) {
    if (typeof v !== "number" || !Number.isInteger(v)) {
      throw new SpecError(
        "bad_rule",
        "totalistic table must contain integers",
        "rule.table",
      );
    }
  }
  const span = states - 1;
  const expected = offsets.length * span + 1 + (rule.include_center ? span : 0);
  if (table.length !== expected) {
    throw new SpecError(
      "bad_rule",
      `totalistic table has ${table.length} entries, expected ${expected}`,
      "rule.table",
    );
  }
}

function checkExpressionRule(
  ruleType: string,
  rule: Record<string, unknown>,
): void {
  if (ruleType !== "expression") return;
  const src = rule.source ?? rule.expression;
  if (typeof src !== "string" || src.trim().length === 0) {
    throw new SpecError("bad_rule", "expression rule requires 'source'", "rule.source");
  }
  compileExpression(src);
}

export function validateModel(raw: unknown): ModelSpec {
  if (!isPlainObject(raw)) {
    throw new SpecError("bad_model", "model must be a JSON object", "");
  }
  const model: Record<string, unknown> = { ...raw };

  // The shared schema closes the top level; keys added by validation
  // (``_offsets``) start with an underscore and are allowed on re-validation.
  for (const key of Object.keys(model)) {
    if (!key.startsWith("_") && !ALLOWED_MODEL_KEYS.has(key)) {
      throw new SpecError("bad_model", `unknown model field(s) ${key}`, key);
    }
  }

  const id = requireNonEmptyString(model, "id", "id");
  if (id.length < 2 || id.length > 64 || !ID_RE.test(id)) {
    throw new SpecError(
      "bad_model",
      "id must match ^[a-z0-9_]+$ and be 2..64 characters",
      "id",
    );
  }
  const name = requireNonEmptyString(model, "name", "name");
  if (name.length > 120) {
    throw new SpecError("bad_model", "name must be at most 120 characters", "name");
  }
  const categoryRaw = model.category;
  if (
    categoryRaw !== undefined &&
    (typeof categoryRaw !== "string" || !ALLOWED_CATEGORY.has(categoryRaw))
  ) {
    throw new SpecError(
      "bad_model",
      `category must be one of ${[...ALLOWED_CATEGORY].sort().join(", ")}`,
      "category",
    );
  }
  for (const [key, limit] of [
    ["description", 2000],
    ["reference", 500],
  ] as const) {
    const value = model[key];
    if (value !== undefined && (typeof value !== "string" || value.length > limit)) {
      throw new SpecError(
        "bad_model",
        `${key} must be a string of at most ${limit} characters`,
        key,
      );
    }
  }

  const dimsRaw = requireField(model, "dimensions", "dimensions");
  if (
    typeof dimsRaw !== "number" ||
    !Number.isInteger(dimsRaw) ||
    (dimsRaw !== 1 && dimsRaw !== 2 && dimsRaw !== 3)
  ) {
    throw new SpecError(
      "bad_model",
      `dimensions must be 1, 2 or 3, got ${String(dimsRaw)}`,
      "dimensions",
    );
  }
  const dimensions = dimsRaw as Dimensions;

  const states = requireIntInRange(model, "states", 2, 65536);

  const dtypeRaw = model.dtype === undefined ? "int32" : model.dtype;
  if (
    typeof dtypeRaw !== "string" ||
    !(ALLOWED_DTYPE as readonly string[]).includes(dtypeRaw)
  ) {
    throw new SpecError(
      "bad_model",
      `dtype must be one of ${[...ALLOWED_DTYPE].sort().join(", ")}`,
      "dtype",
    );
  }
  const dtype: Dtype = dtypeRaw as Dtype;

  const nbhRaw = requireField(model, "neighborhood", "neighborhood");
  if (!isPlainObject(nbhRaw)) {
    throw new SpecError(
      "bad_model",
      "neighborhood must be an object with a type",
      "neighborhood",
    );
  }
  const nbh: Record<string, unknown> = nbhRaw;
  for (const key of Object.keys(nbh)) {
    if (!ALLOWED_NEIGHBORHOOD_KEYS.has(key)) {
      throw new SpecError(
        "bad_neighborhood",
        `unknown neighborhood field(s) ${key}`,
        "neighborhood",
      );
    }
  }
  if (typeof nbh.type !== "string") {
    throw new SpecError(
      "bad_model",
      "neighborhood must be an object with a type",
      "neighborhood",
    );
  }
  const radiusRaw = nbh.radius === undefined ? 1 : nbh.radius;
  if (typeof radiusRaw !== "number" || !Number.isInteger(radiusRaw)) {
    throw new SpecError(
      "bad_neighborhood",
      `radius must be an integer, got ${String(radiusRaw)}`,
      "neighborhood.radius",
    );
  }
  const offsets = expandOffsets(
    dimensions,
    nbh.type,
    radiusRaw,
    nbh.offsets === undefined ? undefined : (nbh.offsets as number[][]),
  );

  const boundaryRaw = requireField(model, "boundary", "boundary");
  if (
    typeof boundaryRaw !== "string" ||
    !(ALLOWED_BOUNDARY as readonly string[]).includes(boundaryRaw)
  ) {
    throw new SpecError(
      "unknown_boundary",
      `boundary must be one of ${[...ALLOWED_BOUNDARY].sort().join(", ")}`,
      "boundary",
    );
  }
  const boundary = boundaryRaw as BoundaryType;

  const updateRaw = requireField(model, "update", "update");
  if (
    typeof updateRaw !== "string" ||
    !(ALLOWED_UPDATE as readonly string[]).includes(updateRaw)
  ) {
    throw new SpecError(
      "unknown_update",
      `update must be one of ${[...ALLOWED_UPDATE].sort().join(", ")}`,
      "update",
    );
  }
  const update = updateRaw as UpdateMode;

  const ruleRaw = requireField(model, "rule", "rule");
  if (!isPlainObject(ruleRaw)) {
    throw new SpecError("bad_model", "rule must be an object with a type", "rule");
  }
  const rule: Record<string, unknown> = ruleRaw;
  const ruleType = rule.type;
  if (
    typeof ruleType !== "string" ||
    !(KNOWN_RULE_TYPES as readonly string[]).includes(ruleType)
  ) {
    throw new SpecError(
      "unknown_rule_type",
      `unknown rule type ${String(ruleType)}; expected one of ${[
        ...KNOWN_RULE_TYPES,
      ].sort().join(", ")}`,
      "rule.type",
    );
  }

  const spec: ModelSpec = {
    id,
    name,
    dimensions,
    states,
    dtype,
    neighborhood: {
      type: nbh.type as NeighborhoodSpec["type"],
      radius: nbh.radius as number | undefined,
      offsets: nbh.offsets as number[][] | undefined,
    },
    boundary,
    background: 0,
    update,
    rule: rule as unknown as RuleSpec,
  };

  // Per-rule contract checks live here so both engines reject invalid models
  // at load time, not just when a rule happens to be instantiated.
  checkRuleStates(ruleType, states);

  checkElementaryRule(ruleType, rule, dimensions, states, offsets);
  checkCyclicRule(ruleType, rule);
  checkContinuousRule(ruleType, rule, dtype, update, offsets, dimensions);
  checkDtypeForRule(ruleType, dtype);
  checkTotalisticRule(ruleType, rule, states, offsets);
  checkExpressionRule(ruleType, rule);

  const bgRaw = model.background === undefined ? 0 : model.background;
  if (typeof bgRaw !== "number") {
    throw new SpecError("bad_model", "background must be a number", "background");
  }
  if (!Number.isFinite(bgRaw)) {
    throw new SpecError("bad_model", "background must be finite", "background");
  }
  if (dtype === "int32" && !Number.isInteger(bgRaw)) {
    throw new SpecError(
      "bad_background",
      "background must be an integer for int32 grids",
      "background",
    );
  }
  spec.background = bgRaw;

  if (model.parameters !== undefined) {
    if (!isPlainObject(model.parameters)) {
      throw new SpecError("bad_model", "parameters must be an object", "parameters");
    }
    spec.parameters = model.parameters as Record<string, number>;
  }

  const ds = model.defaultSize;
  if (ds && !isPlainObject(ds)) {
    throw new SpecError("bad_default_size", "defaultSize must be an object", "defaultSize");
  }
  if (isPlainObject(ds) && Object.keys(ds).length > 0) {
    const shapeKeys: string[] =
      dimensions === 1
        ? ["width"]
        : dimensions === 2
          ? ["height", "width"]
          : ["depth", "height", "width"];
    const shape: number[] = [];
    for (const k of shapeKeys) {
      if (k in ds) {
        const v = ds[k];
        if (typeof v !== "number" || !Number.isInteger(v)) {
          throw new SpecError(
            "bad_default_size",
            `defaultSize.${k} must be an integer, got ${String(v)}`,
            `defaultSize.${k}`,
          );
        }
        shape.push(v);
      }
    }
    if (shape.length > 0) {
      spec.defaultSize = {
        width: typeof ds.width === "number" ? ds.width : undefined,
        height: typeof ds.height === "number" ? ds.height : undefined,
        depth: typeof ds.depth === "number" ? ds.depth : undefined,
      };
      validateShape(shape, dimensions);
    }
  }

  if (typeof model.category === "string") spec.category = model.category;
  if (typeof model.description === "string") spec.description = model.description;

  spec._offsets = offsets;

  if (isPlainObject(model.initialization)) {
    spec.initialization = model.initialization as unknown as InitializationSpec;
  }

  return spec;
}

export function loadLibrary(): Record<string, ModelSpec> {
  const lib: Record<string, ModelSpec> = {};
  lib["game_of_life"] = validateModel(gameOfLifeJson);
  lib["highlife"] = validateModel(highlifeJson);
  lib["seeds"] = validateModel(seedsJson);
  lib["day_and_night"] = validateModel(dayAndNightJson);
  lib["brians_brain"] = validateModel(briansBrainJson);
  lib["star_wars"] = validateModel(starWarsJson);
  lib["immigration"] = validateModel(immigrationJson);
  lib["rule30"] = validateModel(rule30Json);
  lib["rule90"] = validateModel(rule90Json);
  lib["rule110"] = validateModel(rule110Json);
  lib["rule184"] = validateModel(rule184Json);
  lib["cyclic"] = validateModel(cyclicJson);
  lib["forest_fire"] = validateModel(forestFireJson);
  lib["majority"] = validateModel(majorityJson);
  lib["excitable_media"] = validateModel(excitableMediaJson);
  lib["totalistic_demo"] = validateModel(totalisticDemoJson);
  lib["epidemic_sir"] = validateModel(epidemicSirJson);
  lib["rock_paper_scissors"] = validateModel(rockPaperScissorsJson);
  lib["vegetation"] = validateModel(vegetationJson);
  lib["lenia"] = validateModel(leniaJson);
  return lib;
}
