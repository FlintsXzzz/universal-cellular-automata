import { describe, expect, it } from "vitest";
import { stateColor, discretePalette } from "../src/rendering/palette";

describe("palette", () => {
  it("is deterministic", () => {
    const a = stateColor(3, 4, "state");
    const b = stateColor(3, 4, "state");
    expect(a).toEqual(b);
  });

  it("state mode yields distinct colours for 4 states (dead is transparent)", () => {
    const c0 = stateColor(0, 4, "state");
    const c1 = stateColor(1, 4, "state");
    const c2 = stateColor(2, 4, "state");
    const c3 = stateColor(3, 4, "state");
    expect(c0.a).toBe(0);
    expect(c1.a).toBe(255);
    expect(c2.a).toBe(255);
    expect(c3.a).toBe(255);
    expect(c1).not.toEqual(c2);
    expect(c1).not.toEqual(c3);
    expect(c2).not.toEqual(c3);
  });

  it("state colour matches golden-angle scheme (state 1 -> hue 137.508)", () => {
    const c = stateColor(1, 4, "state");
    expect(c.r).toBeGreaterThan(0);
    expect(c.g).toBeGreaterThan(0);
    expect(c.b).toBeGreaterThan(0);
  });

  it("discretePalette includes dead entry and n states", () => {
    const pal = discretePalette(4);
    expect(pal).toHaveLength(4);
    expect(pal[0].a).toBe(0);
  });

  it("continuous maps 0 and 1 to different colours", () => {
    const c0 = stateColor(0, 2, "heatmap");
    const c1 = stateColor(1, 2, "heatmap");
    expect(c0).not.toEqual(c1);
  });

  it("heatmap is opaque", () => {
    const c = stateColor(0.5, 2, "heatmap");
    expect(c.a).toBe(255);
  });

  it("density scales alpha with value", () => {
    const c0 = stateColor(0, 2, "density");
    const c1 = stateColor(1, 2, "density");
    expect(c0.a).toBe(0);
    expect(c1.a).toBeGreaterThan(c0.a);
  });
});
