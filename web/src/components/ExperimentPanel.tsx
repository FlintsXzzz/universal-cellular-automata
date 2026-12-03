/**
 * Experiment panel: parameter sweep over the real engine.
 * Pick a model, a numeric parameter, min/max/steps, seed count and
 * generations. Each run builds a fresh Simulation, steps it, and records the
 * final population. Shows a table and a line chart of mean population per
 * parameter value, plus a CSV download of the real results.
 */

import { useCallback, useState } from "react";
import { Simulation } from "../simulation/simulation";
import { validateModel } from "../simulation/spec";
import type { ModelSpec } from "../simulation/types";

interface ExperimentPanelProps {
  currentModel: ModelSpec;
}

function numericParams(model: ModelSpec): string[] {
  const set = new Set<string>();
  for (const k of Object.keys(model.parameters ?? {})) set.add(`parameters.${k}`);
  const r: any = model.rule;
  for (const k of Object.keys(r)) {
    const v = r[k];
    if (typeof v === "number" && k !== "code") set.add(`rule.${k}`);
  }
  return [...set].sort();
}

function setParam(model: ModelSpec, path: string, value: number): ModelSpec {
  const next = JSON.parse(JSON.stringify(model));
  const [top, key] = path.split(".");
  if (top === "parameters") {
    if (!next.parameters) next.parameters = {};
    next.parameters[key] = value;
  } else {
    (next.rule as any)[key] = value;
  }
  return next;
}

export function ExperimentPanel({ currentModel }: ExperimentPanelProps) {
  const params = numericParams(currentModel);
  const [param, setParamName] = useState(params[0] ?? "");
  const [min, setMin] = useState("0");
  const [max, setMax] = useState("1");
  const [steps, setSteps] = useState("8");
  const [seeds, setSeeds] = useState("3");
  const [generations, setGenerations] = useState("50");
  const [results, setResults] = useState<Array<{ v: number; seed: number; pop: number; gen: number }>>([]);
  const [chartMean, setChartMean] = useState<Map<number, number>>(new Map());
  const [status, setStatus] = useState("");

  const run = useCallback(() => {
    const pmin = Number(min);
    const pmax = Number(max);
    const nSteps = Math.max(2, Math.trunc(Number(steps) || 2));
    const nSeeds = Math.max(1, Math.trunc(Number(seeds) || 1));
    const nGen = Math.max(1, Math.trunc(Number(generations) || 1));
    if (!param || !Number.isFinite(pmin) || !Number.isFinite(pmax)) return;

    const out: Array<{ v: number; seed: number; pop: number; gen: number }> = [];
    const means = new Map<number, number>();
    let ok = 0;
    for (let i = 0; i < nSteps; i++) {
      const v = pmin + (pmax - pmin) * (i / (nSteps - 1));
      let sum = 0;
      let count = 0;
      for (let s = 0; s < nSeeds; s++) {
        try {
          const model = setParam(currentModel, param, v);
          validateModel(model);
          const sim = new Simulation(model, { initialize: true });
          sim.step(nGen);
          const st = sim.statistics();
          out.push({ v, seed: s, pop: st.population, gen: st.generation });
          sum += st.population;
          count++;
          ok++;
        } catch {
          // invalid override for this run — skip
        }
      }
      if (count > 0) means.set(v, sum / count);
    }
    setResults(out);
    setChartMean(means);
    setStatus(`Ran ${out.length} runs (${ok} successful) across ${nSteps} values × ${nSeeds} seeds.`);
  }, [currentModel, param, min, max, steps, seeds, generations]);

  const csv = useCallback(() => {
    let text = "parameter,seed,generation,population\n";
    for (const r of results) {
      text += `${param},${r.seed},${r.gen},${r.pop}\n`;
    }
    const url = "data:text/csv;charset=utf-8," + encodeURIComponent(text);
    const a = document.createElement("a");
    a.href = url;
    a.download = `sweep_${currentModel.id}_${param}.csv`;
    a.click();
  }, [results, param, currentModel.id]);

  // line chart: x = parameter value, y = mean population
  return (
    <div className="panel">
      <div className="panel-header">
        <span className="panel-title">Experiment</span>
      </div>
      <div className="panel-body">
        <div className="section">
          <div className="section-title">Sweep</div>
          <div className="control-row" style={{ flexDirection: "column", gap: 6 }}>
            <div className="field" style={{ width: 150 }}>
              <label>parameter</label>
              <select value={param} onChange={(e) => setParamName(e.target.value)}>
                {params.map((p) => <option key={p} value={p}>{p}</option>)}
              </select>
            </div>
            <div className="control-row" style={{ gap: 8 }}>
              <div className="field" style={{ width: 90 }}>
                <label>min</label>
                <input value={min} onChange={(e) => setMin(e.target.value)} />
              </div>
              <div className="field" style={{ width: 90 }}>
                <label>max</label>
                <input value={max} onChange={(e) => setMax(e.target.value)} />
              </div>
              <div className="field" style={{ width: 80 }}>
                <label>steps</label>
                <input value={steps} onChange={(e) => setSteps(e.target.value)} />
              </div>
              <div className="field" style={{ width: 80 }}>
                <label>seeds</label>
                <input value={seeds} onChange={(e) => setSeeds(e.target.value)} />
              </div>
              <div className="field" style={{ width: 90 }}>
                <label>generations</label>
                <input value={generations} onChange={(e) => setGenerations(e.target.value)} />
              </div>
            </div>
            <div className="control-row" style={{ gap: 8 }}>
              <button onClick={run} className="accent">Run sweep</button>
              {results.length > 0 && (
                <button onClick={csv} className="ghost">Download CSV</button>
              )}
            </div>
            {status && <div className="hint">{status}</div>}
          </div>
        </div>

        {results.length > 0 && (
          <>
            <div className="section">
              <div className="section-title">Mean population per parameter value</div>
              <div style={{ height: 110, width: "100%", position: "relative" }}>
                <canvas
                  ref={el => {
                    if (!el) return;
                    const dpr = Math.max(1, window.devicePixelRatio || 1);
                    const cssW = el.clientWidth;
                    const cssH = el.clientHeight;
                    el.width = Math.floor(cssW * dpr);
                    el.height = Math.floor(cssH * dpr);
                    const ctx = el.getContext("2d")!;
                    const w = el.width;
                    const h = el.height;
                    ctx.clearRect(0, 0, w, h);
                    const entries = [...chartMean.entries()].sort((a, b) => a[0] - b[0]);
                    if (entries.length < 2) return;
                    const xs = entries.map((e) => e[0]);
                    const ys = entries.map((e) => e[1]);
                    const x0 = Math.min(...xs);
                    const x1 = Math.max(...xs);
                    const y0 = Math.min(0, ...ys);
                    const y1 = Math.max(...ys);
                    const rx = x1 === x0 ? 1 : x1 - x0;
                    const ry = y1 === y0 ? 1 : y1 - y0;
                    ctx.beginPath();
                    ctx.strokeStyle = "rgb(34, 211, 238)";
                    ctx.lineWidth = 2;
                    ctx.fillStyle = "rgba(34, 211, 238, 0.15)";
                    entries.forEach(([x, y], i) => {
                      const px = ((x - x0) / rx) * w;
                      const py = h - ((y - y0) / ry) * h;
                      if (i === 0) ctx.moveTo(px, py);
                      else ctx.lineTo(px, py);
                    });
                    ctx.stroke();
                    // area fill under line to baseline y0
                    ctx.lineTo(w, h);
                    ctx.lineTo(0, h);
                    ctx.closePath();
                    ctx.fill();
                    // axes
                    ctx.strokeStyle = "rgba(34, 211, 238, 0.25)";
                    ctx.lineWidth = 1;
                    ctx.beginPath();
                    ctx.moveTo(0, h - ((0 - y0) / ry) * h);
                    ctx.lineTo(w, h - ((0 - y0) / ry) * h);
                    ctx.stroke();
                  }}
                />
              </div>
              <table className="table">
                <thead>
                  <tr>
                    <th>{param}</th>
                    <th>seed</th>
                    <th>generation</th>
                    <th>population</th>
                  </tr>
                </thead>
                <tbody>
                  {results.map((r) => (
                    <tr key={`${r.v}-${r.seed}`}>
                      <td className="mono">{r.v.toFixed(4)}</td>
                      <td className="mono">{r.seed}</td>
                      <td className="mono">{r.gen}</td>
                      <td className="mono">{r.pop}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </>
        )}
      </div>
    </div>
  );
}
