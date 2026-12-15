import { describe, expect, it } from "vitest";
import { validateModel, loadLibrary } from "../src/simulation/spec";
import { Simulation } from "../src/simulation/simulation";
import { SpecError } from "../src/simulation/errors";
import { expandOffsets } from "../src/simulation/neighborhood";
import { Grid } from "../src/simulation/grid";
import { validateShape } from "../src/simulation/shape";
import { buildRule } from "../src/simulation/rules";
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

  it("accepts a shape exactly at MAX_CELLS and rejects one cell over", () => {
    // MAX_CELLS is 1 << 24 = 4096 * 4096; validateShape is pure arithmetic,
    // so this boundary needs no grid allocation.
    expect(validateShape([4096, 4096], 2)).toEqual([4096, 4096]);
    expect(() => validateShape([4096, 4097], 2)).toThrow(SpecError);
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

function codeOf(m: unknown): string {
  try {
    validateModel(m as ModelSpec);
  } catch (e) {
    return (e as SpecError).code;
  }
  throw new Error("expected validation to fail");
}

describe("strict JSON integer checks (contract parity with Python)", () => {
  it("rejects non-integer dimensions/states/radius/offset components/defaultSize", () => {
    expect(codeOf({ ...base(), dimensions: 1.5 })).toBe("bad_model");
    expect(codeOf({ ...base(), dimensions: true })).toBe("bad_model");
    expect(codeOf({ ...base(), dimensions: "2" })).toBe("bad_model");
    expect(codeOf({ ...base(), states: 2.5 })).toBe("bad_model");
    expect(codeOf({ ...base(), states: true })).toBe("bad_model");
    expect(codeOf({ ...base(), states: "3" })).toBe("bad_model");
    expect(codeOf({ ...base(), neighborhood: { type: "moore", radius: 1.5 } })).toBe("bad_neighborhood");
    expect(codeOf({ ...base(), neighborhood: { type: "moore", radius: true } })).toBe("bad_neighborhood");
    expect(codeOf({ ...base(), neighborhood: { type: "moore", radius: "1" } })).toBe("bad_neighborhood");
    expect(codeOf({ ...base(), neighborhood: { type: "custom", offsets: [[1.5, 0]] } })).toBe("bad_neighborhood");
    expect(codeOf({ ...base(), neighborhood: { type: "custom", offsets: [[true, 0]] } })).toBe("bad_neighborhood");
    expect(codeOf({ ...base(), neighborhood: { type: "custom", offsets: [["1", 0]] } })).toBe("bad_neighborhood");
    expect(codeOf({ ...base(), defaultSize: { width: 1.5, height: 2 } })).toBe("bad_default_size");
    expect(codeOf({ ...base(), defaultSize: { width: true, height: 2 } })).toBe("bad_default_size");
    expect(codeOf({ ...base(), defaultSize: { width: "10", height: 2 } })).toBe("bad_default_size");
    expect(codeOf({ ...base(), defaultSize: "abc" })).toBe("bad_default_size");
  });

  it("expandOffsets rejects non-integer radius/offsets when called directly", () => {
    expect(() => expandOffsets(2, "moore", 1.5)).toThrow(SpecError);
    expect(() => expandOffsets(2, "moore", true as unknown as number)).toThrow(SpecError);
    expect(() => expandOffsets(2, "custom", 1, [[1.5, 0]])).toThrow(SpecError);
  });

  it("rejects non-integral/non-finite backgrounds for int32 and allows fractions for float32", () => {
    expect(codeOf({ ...base(), background: 0.5 })).toBe("bad_background");
    expect(codeOf({ ...base(), background: Infinity })).toBe("bad_model");
    expect(codeOf({ ...base(), background: NaN })).toBe("bad_model");
    expect(codeOf({ ...base(), background: "0" })).toBe("bad_model");
    const lenia = loadLibrary()["lenia"] as ModelSpec;
    expect(() => validateModel({ ...lenia, background: 0.25 })).not.toThrow();
  });

  it("preserves optional category/description metadata", () => {
    const m = validateModel({ ...base(), category: "custom", description: "desc" });
    expect(m.category).toBe("custom");
    expect(m.description).toBe("desc");
  });
});

describe("shared-schema enforcement (top level, identity, continuous kernel)", () => {
  it("rejects unknown model and neighborhood keys", () => {
    expect(codeOf({ ...base(), surprise: 1 })).toBe("bad_model");
    expect(
      codeOf({ ...base(), neighborhood: { type: "moore", radius: 1, torus: true } }),
    ).toBe("bad_neighborhood");
  });

  it("enforces identity and metadata bounds", () => {
    for (const id of ["Bad ID!", "t", "x".repeat(65)]) {
      expect(codeOf({ ...base(), id })).toBe("bad_model");
    }
    expect(codeOf({ ...base(), category: "nope" })).toBe("bad_model");
    expect(codeOf({ ...base(), name: "x".repeat(121) })).toBe("bad_model");
  });

  it("requires the neighborhood to cover the continuous kernel radius", () => {
    const lenia = loadLibrary()["lenia"] as ModelSpec;
    expect(codeOf({ ...lenia, rule: { ...lenia.rule, radius: 14 } })).toBe("bad_rule");
    expect(codeOf({ ...lenia, rule: { ...lenia.rule, radius: 65 } })).toBe("bad_rule");
  });
});

describe("per-rule validation at load time (contract parity with Python)", () => {
  const elementary1d = {
    dimensions: 1,
    states: 2,
    neighborhood: { type: "custom" as const, offsets: [[-1], [1]] },
  };

  it("elementary code must be an int in 0..255 and offsets exactly [-1, +1]", () => {
    for (const code of [256, -1, 1.5, "30"]) {
      expect(
        codeOf({ ...base(), ...elementary1d, rule: { type: "elementary", code } }),
      ).toBe("bad_rule");
    }
    expect(
      codeOf({
        ...base(),
        dimensions: 1,
        states: 2,
        neighborhood: { type: "custom", offsets: [[-2], [1]] },
        rule: { type: "elementary", code: 30 },
      }),
    ).toBe("bad_neighborhood");
  });

  it("state-count constraints for rule families", () => {
    for (const type of ["immigration", "epidemic", "stochastic_fire"] as const) {
      expect(codeOf({ ...base(), states: 2, rule: { type } })).toBe("bad_model");
    }
    expect(codeOf({ ...base(), states: 3, rule: { type: "vegetation" } })).toBe("bad_model");
    expect(codeOf({ ...base(), states: 2, rule: { type: "excitable" } })).toBe("bad_model");
    expect(codeOf({ ...base(), states: 2, rule: { type: "generations" } })).toBe("bad_model");
  });

  it("cyclic threshold, continuous sigma/dtype/update and discrete dtype", () => {
    expect(codeOf({ ...base(), rule: { type: "cyclic", threshold: 0 } })).toBe("bad_rule");
    expect(codeOf({ ...base(), rule: { type: "cyclic", threshold: 1.5 } })).toBe("bad_rule");
    const lenia = loadLibrary()["lenia"] as ModelSpec;
    expect(codeOf({ ...lenia, rule: { type: "continuous", sigma: 0 } })).toBe("bad_rule");
    expect(codeOf({ ...lenia, rule: { type: "continuous", sigma: -1 } })).toBe("bad_rule");
    expect(codeOf({ ...lenia, dtype: "int32" })).toBe("bad_model");
    expect(codeOf({ ...lenia, update: "sequential" })).toBe("bad_model");
    expect(codeOf({ ...base(), dtype: "float32" })).toBe("bad_model");
  });

  it("totalistic table has exactly the required length and expressions must parse", () => {
    const m = { ...base(), states: 3, neighborhood: { type: "moore" as const, radius: 1 } };
    // 8 offsets * (3 - 1) + 1 = 17 entries; include_center adds 2 more.
    expect(codeOf({ ...m, rule: { type: "totalistic", table: [0, 1] } })).toBe("bad_rule");
    expect(codeOf({ ...m, rule: { type: "totalistic", table: new Array<number>(18).fill(0) } })).toBe("bad_rule");
    expect(
      codeOf({ ...m, rule: { type: "totalistic", include_center: true, table: new Array<number>(17).fill(0) } }),
    ).toBe("bad_rule");
    expect(codeOf({ ...base(), rule: { type: "expression", source: "if(1," } })).toBe("bad_expression");
    expect(codeOf({ ...base(), rule: { type: "expression", source: "" } })).toBe("bad_rule");
  });

  it("buildRule performs constructor checks even when called directly", () => {
    expect(() => buildRule({ type: "elementary", code: 256 }, 2, [[-1], [1]])).toThrow(SpecError);
    expect(() => buildRule({ type: "cyclic", threshold: 0 }, 3, [[-1], [1]])).toThrow(SpecError);
    expect(() => buildRule({ type: "totalistic", table: [0, 1] }, 3, [[-1], [1]])).toThrow(SpecError);
  });
});
