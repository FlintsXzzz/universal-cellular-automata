/**
 * Pattern library: the 9 patterns, each with a real canvas thumbnail rendered
 * from the pattern's cell list. Clicking places the pattern at the selected
 * cell, or at the canvas centre when nothing is selected.
 */

import { useCallback, useEffect, useRef } from "react";
import { stateColor } from "../rendering/palette";
import type { Simulation } from "../simulation/simulation";
import { Transform, screenToCell } from "../rendering/viewport";

import blinker from "../patterns/blinker.json";
import block from "../patterns/block.json";
import glider from "../patterns/glider.json";
import beacon from "../patterns/beacon.json";
import pulsar from "../patterns/pulsar.json";
import gosper from "../patterns/gosper_glider_gun.json";
import lwss from "../patterns/lwss.json";
import rPentomino from "../patterns/r_pentomino.json";
import toad from "../patterns/toad.json";

interface Pattern {
  id: string;
  name: string;
  width: number;
  height: number;
  cells: number[][];
}

const PATTERNS: Pattern[] = [
  blinker, block, glider, beacon, pulsar, gosper, lwss, rPentomino, toad,
].map((p: any) => ({
  id: p.name.toLowerCase().replace(/\s+/g, "_"),
  name: p.name,
  width: p.width,
  height: p.height,
  cells: p.cells,
}));

const THUMB_W = 44;
const THUMB_H = 28;

function PatternThumb({ pat }: { pat: Pattern }) {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;
    ctx.fillStyle = "#06080e";
    ctx.fillRect(0, 0, THUMB_W, THUMB_H);
    const scale = Math.min(THUMB_W / Math.max(1, pat.width), THUMB_H / Math.max(1, pat.height));
    const ox = (THUMB_W - pat.width * scale) / 2;
    const oy = (THUMB_H - pat.height * scale) / 2;
    const c = stateColor(1, 2, "state");
    ctx.fillStyle = `rgb(${c.r},${c.g},${c.b})`;
    for (const [x, y] of pat.cells) {
      ctx.fillRect(ox + x * scale, oy + y * scale, Math.max(1, scale), Math.max(1, scale));
    }
  }, [pat]);
  return (
    <canvas
      ref={canvasRef}
      width={THUMB_W}
      height={THUMB_H}
      role="img"
      aria-label={`${pat.name} pattern preview`}
      style={{
        border: "1px solid #1f2a3a",
        borderRadius: "4px",
        background: "#06080e",
        display: "block",
      }}
    />
  );
}

interface PatternLibraryProps {
  sim: Simulation | null;
  selected: { col: number; row: number } | null;
  transform: Transform;
  canvasW: number;
  canvasH: number;
  onPlace: (cells: Array<[number, number]>) => void;
}

export function PatternLibrary({
  sim,
  selected,
  transform,
  canvasW,
  canvasH,
  onPlace,
}: PatternLibraryProps) {
  const place = useCallback(
    (pat: Pattern) => {
      if (!sim) return;
      let target: { col: number; row: number };
      if (selected) {
        target = selected;
      } else {
        const cx = canvasW / 2;
        const cy = canvasH / 2;
        const cols = sim.grid.dims >= 2 ? sim.grid.shape[1] : sim.grid.shape[0];
        const rows = sim.grid.shape[0];
        const hit = screenToCell(cx, cy, cols, rows, transform);
        if (!hit) return;
        target = hit;
      }
      const x0 = Math.floor(pat.width / 2);
      const y0 = Math.floor(pat.height / 2);
      const shape = sim.grid.shape;
      const gridRows = shape[0];
      const gridCols = shape[1] || shape[0];
      const cells: Array<[number, number]> = [];
      for (const [x, y] of pat.cells) {
        const col = target.col + (x - x0);
        const row = target.row + (y - y0);
        if (row >= 0 && row < gridRows && col >= 0 && col < gridCols) {
          cells.push([row, col]);
        }
      }
      if (cells.length > 0) onPlace(cells);
    },
    [sim, selected, transform, canvasW, canvasH, onPlace],
  );

  return (
    <div className="panel">
      <div className="panel-header">
        <span className="panel-title">Pattern library</span>
      </div>
      <div className="panel-body">
        <div className="section">
          <div className="section-title">Patterns</div>
          <div className="pattern-list">
            {PATTERNS.map((pat) => (
              <button
                key={pat.id}
                className="pattern-item"
                onClick={() => place(pat)}
                title={pat.name}
              >
                <div className="item-thumb"><PatternThumb pat={pat} /></div>
                <div className="item-meta">
                  <span className="item-name">{pat.name}</span>
                  <span className="item-desc">{pat.width}×{pat.height} · {pat.cells.length} cells</span>
                </div>
              </button>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
