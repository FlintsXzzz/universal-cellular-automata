/**
 * Pure pattern placement. Writes a pattern's cell list into a grid at a
 * target cell (the pattern's centre is aligned to the target). Returns the
 * number of cells actually written (cells outside the grid are skipped).
 */

import { Grid } from "../simulation/grid";

export interface PatternLike {
  width: number;
  height: number;
  cells: number[][];
}

export function placePattern(
  grid: Grid,
  pattern: PatternLike,
  targetCol: number,
  targetRow: number,
  value = 1,
): number {
  const shape = grid.shape;
  const gridRows = shape[0];
  const gridCols = shape[1] || shape[0];
  const x0 = Math.floor(pattern.width / 2);
  const y0 = Math.floor(pattern.height / 2);
  let placed = 0;
  for (const [x, y] of pattern.cells) {
    const col = targetCol + (x - x0);
    const row = targetRow + (y - y0);
    if (row >= 0 && row < gridRows && col >= 0 && col < gridCols) {
      grid.set([row, col], value);
      placed++;
    }
  }
  return placed;
}
