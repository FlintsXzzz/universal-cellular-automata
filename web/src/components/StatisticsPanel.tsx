/**
 * Live statistics: population, density, generation, states distribution,
 * entropy, ms/step, cells/sec. The population sparkline is drawn from real
 * engine history (samples taken each step), never simulated data.
 */

import { useCallback, useEffect, useRef, useState } from "react";
import { stateColor } from "../rendering/palette";
import type { Statistics } from "../simulation/types";
import type { Simulation } from "../simulation/simulation";

interface StatisticsPanelProps {
  stats: Statistics | null;
  sim: Simulation | null;
  cellCount: number;
}

export function StatisticsPanel({ stats, sim, cellCount }: StatisticsPanelProps) {
  const [history, setHistory] = useState<Array<{ g: number; p: number }>>([]);
  const sparkRef = useRef<HTMLCanvasElement>(null);

  // Append a real sample each time the engine publishes new statistics.
  useEffect(() => {
    if (!stats) return;
    setHistory((h) => {
      const next = [...h, { g: stats.generation, p: stats.population }];
      return next.slice(-240);
    });
  }, [stats]);

  const drawSparkline = useCallback(() => {
    const canvas = sparkRef.current;
    if (!canvas || history.length < 2) return;
    const dpr = Math.max(1, window.devicePixelRatio || 1);
    const cssW = canvas.clientWidth;
    const cssH = canvas.clientHeight;
    if (cssW === 0 || cssH === 0) return;
    canvas.width = Math.floor(cssW * dpr);
    canvas.height = Math.floor(cssH * dpr);
    const ctx = canvas.getContext("2d");
    if (!ctx) return;
    const w = canvas.width;
    const h = canvas.height;
    ctx.clearRect(0, 0, w, h);
    const maxPop = Math.max(1, ...history.map((x) => x.p));
    ctx.beginPath();
    ctx.strokeStyle = "rgb(34, 211, 238)";
    ctx.lineWidth = 1;
    history.forEach((x, i) => {
      const px = (i / (history.length - 1)) * w;
      const py = h - (x.p / maxPop) * h;
      if (i === 0) ctx.moveTo(px, py);
      else ctx.lineTo(px, py);
    });
    ctx.stroke();
  }, [history]);

  useEffect(() => {
    drawSparkline();
  }, [drawSparkline]);

  // Redraw when the panel is resized, not only when a new sample arrives.
  useEffect(() => {
    const canvas = sparkRef.current;
    if (!canvas || typeof ResizeObserver === "undefined") return;
    const observer = new ResizeObserver(() => drawSparkline());
    observer.observe(canvas);
    return () => observer.disconnect();
  }, [drawSparkline]);

  const ms = stats?.durationMs ?? 0;
  const stepsPerSec = ms > 0 ? 1000 / ms : 0;
  const cellsPerSec = stepsPerSec * cellCount;

  const counts = stats?.stateCounts ?? [];
  const nStates = sim?.states ?? 2;

  return (
    <div className="panel">
      <div className="panel-header">
        <span className="panel-title">Statistics</span>
      </div>
      <div className="panel-body">
        <div className="section">
          <div className="section-title">Population over time</div>
          <div className="sparkline">
            <canvas ref={sparkRef} />
          </div>
        </div>

        <div className="section">
          <div className="section-title">State distribution</div>
          <div className="state-bars">
            {counts.map((c, i) => {
              const total = cellCount || 1;
              const pct = total > 0 ? (c / total) * 100 : 0;
              const color = stateColor(i, nStates, "state");
              return (
                <div
                  key={i}
                  className={`state-bar ${c === 0 ? "zero" : ""}`}
                  style={{
                    flex: 1,
                    height: `${pct}%`,
                    backgroundColor:
                      c === 0 ? "#1f2a3a" : `rgb(${color.r},${color.g},${color.b})`,
                    opacity: c === 0 ? 0.45 : 1,
                  }}
                  title={`state ${i}: ${c}`}
                />
              );
            })}
          </div>
        </div>

        <div className="section">
          <div className="kv"><span className="k">generation</span><span className="v accent mono">{stats?.generation ?? 0}</span></div>
          <div className="kv"><span className="k">population</span><span className="v mono">{stats?.population ?? 0}</span></div>
          <div className="kv"><span className="k">density</span><span className="v mono">{(stats?.density ?? 0).toFixed(4)}</span></div>
          <div className="kv"><span className="k">entropy (bits)</span><span className="v mono">{(stats?.entropy ?? 0).toFixed(3)}</span></div>
          <div className="kv"><span className="k">ms/step</span><span className="v mono">{ms.toFixed(2)}</span></div>
          <div className="kv"><span className="k">cells/sec</span><span className="v mono">{isFinite(cellsPerSec) ? Math.round(cellsPerSec).toLocaleString() : "—"}</span></div>
        </div>
      </div>
    </div>
  );
}
