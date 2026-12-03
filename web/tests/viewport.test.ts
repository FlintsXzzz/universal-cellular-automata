import { describe, expect, it } from "vitest";
import { fitTransform, cellToScreen, screenToCell, zoomAt, pan } from "../src/rendering/viewport";

describe("viewport", () => {
  it("fitTransform centres the grid", () => {
    const t = fitTransform(600, 400, 120, 80);
    const cx = t.offsetX + 120 * t.scale / 2;
    const cy = t.offsetY + 80 * t.scale / 2;
    expect(cx).toBeCloseTo(300, 1);
    expect(cy).toBeCloseTo(200, 1);
  });

  it("fitTransform never exceeds maxScale", () => {
    const t = fitTransform(10000, 10000, 10, 10, { minScale: 0.01, maxScale: 3 });
    expect(t.scale).toBeLessThanOrEqual(48);
    expect(t.scale).toBe(3);
  });

  it("fitTransform never goes below minScale", () => {
    const t = fitTransform(10, 10, 1000, 1000, { minScale: 0.5, maxScale: 48 });
    expect(t.scale).toBeGreaterThanOrEqual(0.5);
  });

  it("fitTransform integer-friendly scale when >= 1 px/cell", () => {
    const t = fitTransform(600, 400, 120, 80);
    expect(t.scale >= 1).toBe(true);
    expect(Number.isInteger(t.scale)).toBe(true);
  });

  it("screenToCell inverts cellToScreen", () => {
    const t = fitTransform(600, 400, 120, 80);
    for (let row = 0; row < 80; row += 7) {
      for (let col = 0; col < 120; col += 11) {
        const screen = cellToScreen(col, row, t);
        const cell = screenToCell(screen.x + t.scale / 2, screen.y + t.scale / 2, 120, 80, t);
        expect(cell).toEqual({ col, row });
      }
    }
  });

  it("screenToCell returns null outside the grid", () => {
    const t = fitTransform(600, 400, 120, 80);
    expect(screenToCell(-1, 200, 120, 80, t)).toBeNull();
    expect(screenToCell(600, 200, 120, 80, t)).toBeNull();
    expect(screenToCell(200, 400, 120, 80, t)).toBeNull();
    expect(screenToCell(200, -1, 120, 80, t)).toBeNull();
  });

  it("zoomAt keeps the anchor pinned and clamps", () => {
    const base = fitTransform(600, 400, 120, 80);
    const px = 300, py = 200;
    const zoomed = zoomAt(base, px, py, 4);
    expect(zoomed.scale).toBe(base.scale * 4);
    const worldX = (px - base.offsetX) / base.scale;
    const worldY = (py - base.offsetY) / base.scale;
    expect(px - worldX * zoomed.scale).toBeCloseTo(zoomed.offsetX, 4);
    expect(py - worldY * zoomed.scale).toBeCloseTo(zoomed.offsetY, 4);

    const clamped = zoomAt(zoomed, px, py, 1e6);
    expect(clamped.scale).toBeLessThanOrEqual(48);
    const unclamped = zoomAt(zoomed, px, py, 1e-9);
    expect(unclamped.scale).toBeGreaterThanOrEqual(1 / 16);
  });

  it("pan moves the transform by screen deltas", () => {
    const base = fitTransform(600, 400, 120, 80);
    const moved = pan(base, 50, -30);
    expect(moved.scale).toBe(base.scale);
    expect(moved.offsetX).toBe(base.offsetX + 50);
    expect(moved.offsetY).toBe(base.offsetY - 30);
  });
});
