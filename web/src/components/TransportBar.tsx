/**
 * Playback controls and live readouts: generation counter, ms/step.
 */

import { useCallback } from "react";
import type { SimulationControls } from "../hooks/useSimulation";

interface TransportBarProps {
  controls: SimulationControls;
}

export function TransportBar({ controls }: TransportBarProps) {
  const {
    sim,
    playing,
    togglePlay,
    step,
    stepBack,
    canStepBack,
    reset,
    clear,
    randomize,
    setSpeed,
    speed,
    stats,
  } = controls;

  const ms = stats?.durationMs ?? 0;
  const pop = stats?.population ?? 0;
  const cellsPerSec = ms > 0 ? Math.round((1000 / ms) * 1000) / 1000 : 0;

  const handleStepBack = useCallback(() => {
    if (!sim || !canStepBack()) return;
    stepBack();
  }, [sim, canStepBack, stepBack]);

  return (
    <div className="transport">
      <div className="control-row" style={{ gap: 8 }}>
        <button
          className={playing ? "accent" : ""}
          onClick={togglePlay}
          title="Play / pause (space)"
          aria-label={playing ? "Pause" : "Play"}
        >
          {playing ? "❚❚ Pause" : "▶ Play"}
        </button>
        <button
          onClick={() => { controls.setPlaying(false); }}
          title="Stop"
          aria-label="Stop"
        >
          ⏹ Stop
        </button>
        <button onClick={() => step(1)} title="Step forward (s)">
          Step
        </button>
        <button
          disabled={!canStepBack()}
          onClick={handleStepBack}
          title="Step back (b)"
        >
          Back
        </button>
        <button onClick={reset} title="Reset (r)">
          Reset
        </button>
        <button onClick={clear} className="ghost" title="Clear grid">
          Clear
        </button>
        <button onClick={() => randomize(0.3)} className="ghost" title="Randomize">
          Randomize
        </button>
        <div className="field">
          <label htmlFor="speed-range">speed</label>
          <input
            id="speed-range"
            type="range"
            min="0"
            max="120"
            step="1"
            value={speed}
            onChange={(e) => setSpeed(Number(e.target.value))}
            title="steps per second"
          />
          <span className="range-value">{speed === 0 ? "—" : speed}</span>
        </div>
      </div>
      <div className="control-row" style={{ gap: 16 }}>
        <div className="kv">
          <span className="k">generation</span>
          <span className="v accent mono">{controls.generation}</span>
        </div>
        <div className="kv">
          <span className="k">population</span>
          <span className="v mono">{pop}</span>
        </div>
        <div className="kv">
          <span className="k">ms/step</span>
          <span className="v mono">{ms.toFixed(2)}</span>
        </div>
        <div className="kv">
          <span className="k">cells/s</span>
          <span className="v mono">{isFinite(cellsPerSec) ? cellsPerSec : "—"}</span>
        </div>
      </div>
    </div>
  );
}
