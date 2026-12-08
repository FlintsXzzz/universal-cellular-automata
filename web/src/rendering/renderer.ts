/**
 * Canvas 2D renderer for a Grid.
 *
 * Paints the cell layer with a single putImageData (no per-cell fillRect), an
 * optional hairline gridline overlay above a zoom threshold, and a selection /
 * hover highlight. All coordinates are computed in backing pixels so
 * devicePixelRatio is handled crisply: the caller sizes the canvas backing
 * store at cssSize * dpr and passes dpr in.
 */

import { Grid } from "../simulation/grid";
import { Transform, cellRect } from "./viewport";
import { stateColor, PaletteMode, ACCENT } from "./palette";

const HAIRLINE = "rgba(31, 42, 58, 0.55)";
const GRIDLINE_ZOOM_THRESHOLD = 2; // css px per cell

export interface PaintOptions {
  mode: PaletteMode;
  nStates: number;
  showGridlines: boolean;
  selection: { col: number; row: number } | null;
  hover: { col: number; row: number } | null;
  selectionColor?: string;
}

/** Rows and columns for the 2D slice we render (3D grids show the z=0 slice). */
function sliceDims(grid: Grid): { rows: number; cols: number } {
  const dims = grid.dims;
  if (dims === 1) return { rows: 1, cols: grid.shape[0] };
  if (dims === 2) return { rows: grid.shape[0], cols: grid.shape[1] };
  return { rows: grid.shape[1], cols: grid.shape[2] };
}

export function renderGrid(
  ctx: CanvasRenderingContext2D,
  grid: Grid,
  transform: Transform,
  dpr: number,
  opts: PaintOptions,
): void {
  const dims = grid.dims;
  const { rows, cols } = sliceDims(grid);
  // Row stride for the painted 2D slice: 1D is a row, 2D rows are width-wide,
  // 3D paints the z=0 slice so a row is width-wide as well.
  const rowStride = dims === 1 ? 1 : dims === 2 ? grid.shape[1] : grid.shape[2];
  const scale = Math.max(1, dpr);
  const sx = transform.scale * scale;
  const ox = transform.offsetX * scale;
  const oy = transform.offsetY * scale;

  const extentW = Math.max(1, Math.ceil(cols * sx));
  const extentH = Math.max(1, Math.ceil(rows * sx));

  // --- cell layer: one putImageData per paint ---------------------------
  const img = ctx.createImageData(extentW, extentH);
  const data = img.data;
  const buf = new Uint32Array(
    data.buffer,
    data.byteOffset,
    data.byteLength / 4,
  );
  // Little-endian (all browser targets): a 32-bit dword laid out in memory as
  // [r, g, b, a] is written as r | g<<8 | b<<16 | a<<24.
  for (let row = 0; row < rows; row++) {
    const y0 = Math.floor(oy + row * sx);
    const y1 = Math.floor(oy + (row + 1) * sx);
    if (y1 <= y0 || y0 >= extentH) continue;
    const yEnd = Math.min(y1, extentH);
    for (let col = 0; col < cols; col++) {
      const x0 = Math.floor(ox + col * sx);
      const x1 = Math.floor(ox + (col + 1) * sx);
      if (x1 <= x0 || x0 >= extentW) continue;
      const xEnd = Math.min(x1, extentW);
      // Direct flat read: 1D is a row, otherwise row-major on the painted slice.
      const value = grid.data[dims === 1 ? col : row * rowStride + col] as number;
      const c = stateColor(value, opts.nStates, opts.mode);
      const pixel = (c.a << 24) | (c.b << 16) | (c.g << 8) | c.r;
      for (let yy = y0; yy < yEnd; yy++) {
        const base = yy * extentW;
        for (let xx = x0; xx < xEnd; xx++) {
          buf[base + xx] = pixel;
        }
      }
    }
  }
  ctx.putImageData(img, Math.round(ox), Math.round(oy));

  // --- gridlines (hairline, above zoom threshold) -----------------------
  if (opts.showGridlines && transform.scale > GRIDLINE_ZOOM_THRESHOLD) {
    ctx.save();
    ctx.strokeStyle = HAIRLINE;
    ctx.lineWidth = 1;
    ctx.beginPath();
    for (let col = 0; col <= cols; col++) {
      const x = Math.round(ox + col * sx);
      ctx.moveTo(x, 0);
      ctx.lineTo(x, extentH);
    }
    for (let row = 0; row <= rows; row++) {
      const y = Math.round(oy + row * sx);
      ctx.moveTo(0, y);
      ctx.lineTo(extentW, y);
    }
    ctx.stroke();
    ctx.restore();
  }

  // --- selection / hover highlight --------------------------------------
  const highlight = opts.selection ?? opts.hover;
  if (highlight) {
    const r = cellRect(highlight.col, highlight.row, transform);
    ctx.save();
    ctx.strokeStyle =
      opts.selectionColor ?? `rgb(${ACCENT.r},${ACCENT.g},${ACCENT.b})`;
    ctx.lineWidth = 1;
    const x = Math.round(r.x * scale);
    const y = Math.round(r.y * scale);
    const w = Math.max(1, Math.round((r.x + r.w) * scale) - x);
    const h = Math.max(1, Math.round((r.y + r.h) * scale) - y);
    ctx.strokeRect(x, y, w, h);
    ctx.restore();
  }
}
