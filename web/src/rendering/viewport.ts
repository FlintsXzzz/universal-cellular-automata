/**
 * Pure viewport transform for mapping a grid into a canvas.
 *
 * Coordinates:
 *  - grid cell (col, row): col = x axis (width), row = y axis (height).
 *  - screen / canvas: CSS pixels, origin top-left.
 *
 * All functions are pure and have no DOM dependency.
 */

export interface Transform {
  /** Pixels per grid cell (uniform in x and y). */
  scale: number;
  /** CSS x of grid column 0. */
  offsetX: number;
  /** CSS y of grid row 0. */
  offsetY: number;
}

export interface ViewportSpec {
  minScale?: number;
  maxScale?: number;
}

export const DEFAULT_MIN_SCALE = 1 / 16;
export const DEFAULT_MAX_SCALE = 48;

/**
 * Build a transform that fits the whole grid inside the canvas with a small
 * padding, centred. The scale is "integer friendly": when one cell maps to at
 * least one pixel we floor to a whole pixel so cells never render as
 * fractional-width slabs with seams between them.
 */
export function fitTransform(
  canvasW: number,
  canvasH: number,
  cols: number,
  rows: number,
  spec: ViewportSpec = {},
): Transform {
  const minScale = Math.max(1e-4, spec.minScale ?? DEFAULT_MIN_SCALE);
  const maxScale = Math.min(
    DEFAULT_MAX_SCALE,
    Math.max(minScale, spec.maxScale ?? DEFAULT_MAX_SCALE),
  );
  const pad = 8;
  let scale = Math.min(
    (canvasW - pad * 2) / Math.max(1, cols),
    (canvasH - pad * 2) / Math.max(1, rows),
  );
  scale = Math.max(minScale, Math.min(maxScale, scale));
  if (scale >= 1) {
    scale = Math.max(1, Math.floor(scale));
  }
  scale = Math.max(minScale, Math.min(maxScale, scale));
  return {
    scale,
    offsetX: (canvasW - cols * scale) / 2,
    offsetY: (canvasH - rows * scale) / 2,
  };
}

/** Top-left screen corner of the cell's square. */
export function cellToScreen(
  col: number,
  row: number,
  t: Transform,
): { x: number; y: number } {
  return { x: col * t.scale + t.offsetX, y: row * t.scale + t.offsetY };
}

/** Bounding screen rect of a cell (top-left + size). */
export function cellRect(
  col: number,
  row: number,
  t: Transform,
): { x: number; y: number; w: number; h: number } {
  const x = col * t.scale + t.offsetX;
  const y = row * t.scale + t.offsetY;
  return { x, y, w: t.scale, h: t.scale };
}

/**
 * Map a screen point to the cell it falls inside. Returns null when the point
 * lies outside the grid extent.
 */
export function screenToCell(
  x: number,
  y: number,
  cols: number,
  rows: number,
  t: Transform,
): { col: number; row: number } | null {
  const col = Math.floor((x - t.offsetX) / t.scale);
  const row = Math.floor((y - t.offsetY) / t.scale);
  if (col < 0 || col >= cols || row < 0 || row >= rows) return null;
  return { col, row };
}

/**
 * Zoom the transform anchored at screen point (px, py) so the point stays
 * pinned to the same cell. Returns a clamped transform.
 */
export function zoomAt(
  t: Transform,
  px: number,
  py: number,
  factor: number,
  spec: ViewportSpec = {},
): Transform {
  const minScale = Math.max(1e-4, spec.minScale ?? DEFAULT_MIN_SCALE);
  const maxScale = Math.min(
    DEFAULT_MAX_SCALE,
    Math.max(minScale, spec.maxScale ?? DEFAULT_MAX_SCALE),
  );
  const newScale = Math.max(minScale, Math.min(maxScale, t.scale * factor));
  const worldX = (px - t.offsetX) / t.scale;
  const worldY = (py - t.offsetY) / t.scale;
  return {
    scale: newScale,
    offsetX: px - worldX * newScale,
    offsetY: py - worldY * newScale,
  };
}

/** Pan the transform by screen deltas. */
export function pan(t: Transform, dx: number, dy: number): Transform {
  return { scale: t.scale, offsetX: t.offsetX + dx, offsetY: t.offsetY + dy };
}
