import { describe, expect, it } from "vitest";
import { Mulberry32 } from "../src/simulation/rng";

describe("Mulberry32 (docs/SEMANTICS.md section 7)", () => {
  it("seed 0 first 10 nextU32 values match the Python engine", () => {
    const r = new Mulberry32(0);
    expect(r.nextU32()).toBe(1144304738);
    expect(r.nextU32()).toBe(1416247);
    expect(r.nextU32()).toBe(958946056);
    expect(r.nextU32()).toBe(627933444);
    expect(r.nextU32()).toBe(2007157716);
    expect(r.nextU32()).toBe(2340967985);
    expect(r.nextU32()).toBe(2642484575);
    expect(r.nextU32()).toBe(2787370982);
    expect(r.nextU32()).toBe(1958536065);
    expect(r.nextU32()).toBe(2496316458);
  });

  it("seed 0 first 10 random values match the Python engine", () => {
    const r = new Mulberry32(0);
    expect(r.random()).toBeCloseTo(0.26642920868471265, 12);
    expect(r.random()).toBeCloseTo(0.0003297457005828619, 12);
    expect(r.random()).toBeCloseTo(0.2232720274478197, 12);
    expect(r.random()).toBeCloseTo(0.1462021479383111, 12);
    expect(r.random()).toBeCloseTo(0.46732782293111086, 12);
    expect(r.random()).toBeCloseTo(0.5450490827206522, 12);
    expect(r.random()).toBeCloseTo(0.6152513844426721, 12);
    expect(r.random()).toBeCloseTo(0.6489853798411787, 12);
    expect(r.random()).toBeCloseTo(0.45600721263326705, 12);
    expect(r.random()).toBeCloseTo(0.581218967679888, 12);
  });

  it("seed 12345 first 10 random values match the Python engine", () => {
    const r = new Mulberry32(12345);
    expect(r.random()).toBeCloseTo(0.9797282677609473, 12);
    expect(r.random()).toBeCloseTo(0.3067522644996643, 12);
    expect(r.random()).toBeCloseTo(0.484205421525985, 12);
    expect(r.random()).toBeCloseTo(0.817934412509203, 12);
    expect(r.random()).toBeCloseTo(0.5094283693470061, 12);
    expect(r.random()).toBeCloseTo(0.34747186047025025, 12);
    expect(r.random()).toBeCloseTo(0.07375754183158278, 12);
    expect(r.random()).toBeCloseTo(0.7663964673411101, 12);
    expect(r.random()).toBeCloseTo(0.9968264393974096, 12);
    expect(r.random()).toBeCloseTo(0.8250224851071835, 12);
  });
});
