import { describe, expect, it, vi } from "vitest";
import { Grid } from "../src/simulation/grid";
import { renderGrid, type PaintOptions } from "../src/rendering/renderer";
import { stateColor } from "../src/rendering/palette";

const IDENTITY = { scale: 1, offsetX: 0, offsetY: 0 };

function makeCtx() {
  const putImageData = vi.fn();
  const strokeRect = vi.fn();
  const stroke = vi.fn();
  const moveTo = vi.fn();
  const lineTo = vi.fn();
  const ctx = {
    createImageData: (w: number, h: number) => ({
      width: w,
      height: h,
      data: new Uint8ClampedArray(w * h * 4),
    }),
    putImageData,
    strokeRect,
    stroke,
    moveTo,
    lineTo,
    save: vi.fn(),
    restore: vi.fn(),
    beginPath: vi.fn(),
    strokeStyle: "",
    lineWidth: 1,
  };
  return {
    ctx: ctx as unknown as CanvasRenderingContext2D,
    putImageData,
    strokeRect,
    stroke,
    moveTo,
    lineTo,
  };
}

function makeGrid(shape: number[], values: Record<string, number> = {}): Grid {
  const cells = shape.reduce((a, b) => a * b, 1);
  const grid = new Grid(new Int32Array(cells), shape, "int32", "dead", 0);
  for (const [key, value] of Object.entries(values)) {
    grid.set(key.split(",").map(Number), value);
  }
  return grid;
}

function paintOptions(overrides: Partial<PaintOptions> = {}): PaintOptions {
  return {
    mode: "state",
    nStates: 2,
    showGridlines: false,
    selection: null,
    hover: null,
    ...overrides,
  };
}

/** The dword the renderer writes for one palette colour (little-endian RGBA). */
function packed(value: number, nStates = 2): number {
  const c = stateColor(value, nStates, "state");
  return ((c.a << 24) | (c.b << 16) | (c.g << 8) | c.r) >>> 0;
}

function pixels(call: ReturnType<typeof vi.fn>): Uint32Array {
  const img = call.mock.calls[0]?.[0] as ImageData;
  return new Uint32Array(img.data.buffer);
}

describe("renderGrid", () => {
  it("paints a 2D grid with the palette colour of each cell", () => {
    const grid = makeGrid([2, 2], { "0,0": 1, "0,1": 0, "1,0": 0, "1,1": 1 });
    const { ctx, putImageData } = makeCtx();

    renderGrid(ctx, grid, IDENTITY, 1, paintOptions());

    expect(putImageData).toHaveBeenCalledTimes(1);
    expect(putImageData.mock.calls[0]?.slice(1)).toEqual([0, 0]);
    const buf = pixels(putImageData);
    expect(Array.from(buf)).toEqual([packed(1), packed(0), packed(0), packed(1)]);
  });

  it("scales the backing store by devicePixelRatio", () => {
    const grid = makeGrid([1, 1], { "0,0": 1 });
    const { ctx, putImageData } = makeCtx();

    renderGrid(ctx, grid, { scale: 2, offsetX: 0, offsetY: 0 }, 2, paintOptions());

    const buf = pixels(putImageData);
    expect(buf).toHaveLength(16); // 2 css px * dpr 2 => 4x4 backing pixels
    expect(new Set(buf)).toEqual(new Set([packed(1)]));
  });

  it("renders a 1D grid as a single row", () => {
    const grid = makeGrid([4], { "0": 0, "1": 1, "2": 1, "3": 0 });
    const { ctx, putImageData } = makeCtx();

    renderGrid(ctx, grid, IDENTITY, 1, paintOptions());

    expect(Array.from(pixels(putImageData))).toEqual([
      packed(0),
      packed(1),
      packed(1),
      packed(0),
    ]);
  });

  it("renders the z=0 slice of a 3D grid", () => {
    // shape is [depth, height, width]; only the z=0 slice is painted.
    const grid = makeGrid([3, 2, 2], { "0,1,0": 1, "2,0,1": 1 });
    const { ctx, putImageData } = makeCtx();

    renderGrid(ctx, grid, IDENTITY, 1, paintOptions());

    const buf = pixels(putImageData);
    expect(buf).toHaveLength(4); // 2 rows x 2 cols of the slice
    expect(buf[2]).toBe(packed(1)); // row 1, col 0
    expect(buf.filter((p) => p === packed(1))).toHaveLength(1); // z=2 cell hidden
  });

  it("draws gridlines only above the zoom threshold", () => {
    const grid = makeGrid([2, 2]);

    const below = makeCtx();
    renderGrid(below.ctx, grid, { scale: 2, offsetX: 0, offsetY: 0 }, 1, paintOptions({ showGridlines: true }));
    expect(below.stroke).not.toHaveBeenCalled();

    const above = makeCtx();
    renderGrid(above.ctx, grid, { scale: 3, offsetX: 0, offsetY: 0 }, 1, paintOptions({ showGridlines: true }));
    expect(above.stroke).toHaveBeenCalledTimes(1);
    expect(above.moveTo).toHaveBeenCalledTimes(6); // (cols + 1) + (rows + 1)
    expect(above.lineTo).toHaveBeenCalledTimes(6);
  });

  it("outlines the selected cell in backing pixels", () => {
    const { ctx, strokeRect } = makeCtx();

    renderGrid(ctx, makeGrid([2, 2]), { scale: 2, offsetX: 5, offsetY: 10 }, 1, paintOptions({
      selection: { col: 1, row: 0 },
    }));

    expect(strokeRect).toHaveBeenCalledWith(7, 10, 2, 2);
  });

  it("falls back to the hovered cell but prefers the selection", () => {
    const hoverOnly = makeCtx();
    renderGrid(hoverOnly.ctx, makeGrid([2, 2]), { scale: 2, offsetX: 5, offsetY: 10 }, 1, paintOptions({
      hover: { col: 0, row: 1 },
    }));
    expect(hoverOnly.strokeRect).toHaveBeenCalledWith(5, 12, 2, 2);

    const both = makeCtx();
    renderGrid(both.ctx, makeGrid([2, 2]), { scale: 2, offsetX: 5, offsetY: 10 }, 1, paintOptions({
      selection: { col: 1, row: 0 },
      hover: { col: 0, row: 1 },
    }));
    expect(both.strokeRect).toHaveBeenCalledWith(7, 10, 2, 2);
  });

  it("clips cells that fall completely outside the backing store", () => {
    const grid = makeGrid([2, 2], { "0,0": 1, "1,1": 1 });
    const { ctx, putImageData } = makeCtx();

    expect(() =>
      renderGrid(ctx, grid, { scale: 1, offsetX: -100, offsetY: -100 }, 1, paintOptions()),
    ).not.toThrow();

    expect(Array.from(pixels(putImageData)).every((p) => p === 0)).toBe(true);
  });
});
