/**
 * Cell inspector: selected cell coordinates, value, neighbour count, with the
 * ability to edit the cell value directly on the grid.
 */

import { useCallback } from "react";
import { neighborValues } from "../simulation/boundary";
import type { Simulation } from "../simulation/simulation";

interface InspectorProps {
  sim: Simulation | null;
  selected: { col: number; row: number } | null;
}

export function Inspector({ sim, selected }: InspectorProps) {
  if (!sim || !selected) {
    return (
      <div className="panel">
        <div className="panel-header">
          <span className="panel-title">Inspector</span>
        </div>
        <div className="panel-body">
          <div className="hint">Tap a cell on the canvas to inspect it.</div>
        </div>
      </div>
    );
  }

  const { col, row } = selected;
  const value = sim.grid.get([row, col]);
  const neighbors = neighborValues(
    sim.grid,
    [row, col],
    sim.spec.offsets,
    sim.spec.boundary,
    sim.spec.background,
  );
  const liveNeighbors = neighbors.filter((v) => v !== 0).length;

  const setValue = useCallback(
    (e: React.ChangeEvent<HTMLInputElement>) => {
      const v = Number(e.target.value);
      if (Number.isFinite(v)) sim.grid.set([row, col], v);
    },
    [sim, row, col],
  );

  return (
    <div className="panel">
      <div className="panel-header">
        <span className="panel-title">Inspector</span>
      </div>
      <div className="panel-body">
        <div className="inspector-grid">
          <div className="k">col</div><div className="v mono">{col}</div>
          <div className="k">row</div><div className="v mono">{row}</div>
          <div className="k">value</div>
          <div>
            <input
              type="number"
              value={String(value)}
              onChange={setValue}
              style={{ width: 70 }}
            />
          </div>
          <div className="k">neighbours</div><div className="v mono">{neighbors.length}</div>
          <div className="k">live neighbours</div><div className="v mono">{liveNeighbors}</div>
          <div className="k">dtype</div><div className="v mono">{sim.dtype}</div>
          <div className="k">states</div><div className="v mono">{sim.states}</div>
        </div>
        <div className="hint">Neighbour order follows the model's neighbourhood spec (lexicographic offsets).</div>
      </div>
    </div>
  );
}
