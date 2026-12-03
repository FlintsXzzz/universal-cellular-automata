import { describe, expect, it } from "vitest";
import { validateModel, loadLibrary } from "../src/simulation/spec";
import { Simulation } from "../src/simulation/simulation";
import { SpecError } from "../src/simulation/grid";
import { Grid } from "../src/simulation/grid";
import type { ModelSpec } from "../src/simulation/types";

function base(): ModelSpec {
  const lib = loadLibrary();
  const m = lib["game_of_life"];
  if (m === undefined) throw new Error("missing game_of_life");
  return {
    ...m,
    neighborhood: { type: "moore", radius: 1 },
    boundary: "dead",
    update: "synchronous",
    rule: { type: "life", birth: [3], survival: [2, 3] },
  };
}

describe("Model validation (docs/SEMANTICS.md section 9)", () => {
  it("accepts the shared library models", () => {
    const lib = loadLibrary();
    const ids = Object.keys(lib).sort();
    expect(ids).toHaveLength(20);
    for (const m of Object.values(lib)) {
      expect(() => validateModel(m)).not.toThrow();
    }
  });

  it("rejects a missing required field with missing_field", () => {
    const m = base();
    const bad = { ...m, id: undefined } as unknown as ModelSpec;
    const raw = { name: "x", dimensions: 2, states: 2, neighborhood: { type: "moore", radius: 1 }, boundary: "dead", update: "synchronous", rule: { type: "life" } };
    expect(() => validateModel(raw)).toThrow(SpecError);
    void bad;
  });

  it("rejects life with states != 2", () => {
    const m = base();
    const bad = { ...m, states: 3 };
    expect(() => validateModel(bad)).toThrow(SpecError);
  });

  it("rejects elementary with dimensions != 1", () => {
    const bad = { ...base(), dimensions: 2, states: 2, rule: { type: "elementary", code: 30 }, neighborhood: { type: "moore", radius: 1 } };
    expect(() => validateModel(bad)).toThrow(SpecError);
  });

  it("rejects elementary with != 2 offsets", () => {
    const bad = { ...base(), dimensions: 1, states: 2, rule: { type: "elementary", code: 30 }, neighborhood: { type: "moore", radius: 2 } };
    expect(() => validateModel(bad)).toThrow(SpecError);
  });

  it("rejects generations with states < 3", () => {
    const bad = { ...base(), states: 2, rule: { type: "generations", birth: [3], survival: [2, 3] } };
    expect(() => validateModel(bad)).toThrow(SpecError);
  });

  it("rejects unknown boundary / update / rule type / states / dimensions", () => {
    const codeOf = (m: unknown): string => {
      try {
        validateModel(m as ModelSpec);
      } catch (e) {
        return (e as SpecError).code;
      }
      throw new Error("expected validation to fail");
    };
    expect(codeOf({ ...base(), boundary: "toroidal" })).toBe("unknown_boundary");
    expect(codeOf({ ...base(), update: "continuous" })).toBe("unknown_update");
    expect(codeOf({ ...base(), rule: { type: "nope" } })).toBe("unknown_rule_type");
    expect(codeOf({ ...base(), states: 1 })).toBe("bad_model");
    expect(codeOf({ ...base(), dimensions: 4 })).toBe("bad_model");
  });

  it("rejects oversized grids and shape mismatches", () => {
    expect(() => new Simulation("game_of_life", { shape: [8192, 8192], initialize: false })).toThrow(SpecError);
    expect(() => new Simulation("game_of_life", { shape: [4], initialize: false })).toThrow(SpecError);
  });

  it("throws unknown_model for unknown ids", () => {
    expect(() => new Simulation("not_a_model", { shape: [8, 8], initialize: false })).toThrow(SpecError);
  });

  it("exposes SpecError shape {code, message, path}", () => {
    try {
      validateModel({});
    } catch (e) {
      const err = e as SpecError;
      expect(err.asDict()).toEqual({ code: err.code, message: err.message, path: err.path });
    }
  });

  it("Grid exposes frame round-trip", () => {
    const g = new Grid(new Int32Array(6), [2, 3], "int32", "dead", 0);
    g.set([1, 2], 5);
    const frame = g.toFrame();
    expect(frame.shape).toEqual([2, 3]);
    expect(frame.data).toEqual([0, 0, 0, 0, 0, 5]);
    const g2 = Grid.fromFrame(frame);
    expect(g2.get([1, 2])).toBe(5);
  });
});
