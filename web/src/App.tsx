/**
 * Universal Cellular Automata — web studio.
 * Composes the canvas, transport, and panels around the simulation engine.
 */

import { Component, useCallback, useState, type ReactNode } from "react";
import { loadLibrary } from "./simulation/spec";
import { useSimulation } from "./hooks/useSimulation";
import { useViewport } from "./hooks/useViewport";
import { useKeyboard } from "./hooks/useKeyboard";
import { Canvas } from "./components/Canvas";
import { TransportBar } from "./components/TransportBar";
import { ModelPicker } from "./components/ModelPicker";
import { RuleEditor } from "./components/RuleEditor";
import { StatisticsPanel } from "./components/StatisticsPanel";
import { PatternLibrary } from "./components/PatternLibrary";
import { ExperimentPanel } from "./components/ExperimentPanel";
import { ImportExport } from "./components/ImportExport";
import { Inspector } from "./components/Inspector";
import type { PaletteMode } from "./rendering/palette";
import type { ModelSpec } from "./simulation/types";
import type { SimulationControls } from "./hooks/useSimulation";
import type { ViewportControls } from "./hooks/useViewport";

const LIBRARY = loadLibrary();

class ErrorBoundary extends Component<
  { children: ReactNode },
  { error: Error | null }
> {
  state = { error: null as Error | null };

  static getDerivedStateFromError(error: Error) {
    return { error };
  }

  render() {
    if (this.state.error) {
      return (
        <div className="error-inline" style={{ margin: 16 }}>
          <div>
            <span className="code">error[ui]</span> {this.state.error.message}
          </div>
          <button
            className="ghost"
            style={{ marginTop: 8 }}
            onClick={() => this.setState({ error: null })}
          >
            Reset UI
          </button>
        </div>
      );
    }
    return this.props.children;
  }
}

interface StudioPanelsProps {
  controls: SimulationControls;
  editorControls: SimulationControls;
  currentModelId: string;
  currentModel: ModelSpec | undefined;
  onSelectModel: (m: ModelSpec) => void;
  viewport: ViewportControls;
  canvasSize: { w: number; h: number };
}

/** One panel stack, rendered in both the portrait column and the desktop rail. */
function StudioPanels({
  controls,
  editorControls,
  currentModelId,
  currentModel,
  onSelectModel,
  viewport,
  canvasSize,
}: StudioPanelsProps) {
  const sim = controls.sim;
  return (
    <>
      <ModelPicker onLoad={onSelectModel} currentId={currentModelId} />
      {sim && <RuleEditor controls={editorControls} />}
      {sim && (
        <StatisticsPanel stats={controls.stats} sim={sim} cellCount={sim.grid.cellCount} />
      )}
      {sim && (
        <PatternLibrary
          sim={sim}
          selected={viewport.selected}
          transform={viewport.transform}
          canvasW={canvasSize.w || 600}
          canvasH={canvasSize.h || 400}
          onPlace={controls.placePattern}
        />
      )}
      {currentModel && <ExperimentPanel currentModel={currentModel} />}
      <ImportExport controls={editorControls} />
      {sim && <Inspector sim={sim} selected={viewport.selected} />}
    </>
  );
}

export function App() {
  const [currentModelId, setCurrentModelId] = useState<string>("game_of_life");
  const [modelKey, setModelKey] = useState(0);
  const [mode, setMode] = useState<PaletteMode>("state");
  const [gridlines, setGridlines] = useState(false);
  const [canvasSize, setCanvasSize] = useState({ w: 0, h: 0 });
  const handleCanvasSize = useCallback((w: number, h: number) => {
    setCanvasSize((prev) => (prev.w === w && prev.h === h ? prev : { w, h }));
  }, []);

  const controls = useSimulation({ model: currentModelId, key: modelKey });
  const sim = controls.sim;

  const cols = sim
    ? sim.grid.dims >= 2
      ? sim.grid.shape[1]
      : sim.grid.shape[0]
    : 120;
  const rows = sim ? sim.grid.shape[0] : 80;
  const viewport = useViewport(cols, rows);

  useKeyboard({
    " ": () => controls.togglePlay(),
    s: () => controls.step(1),
    b: () => controls.stepBack(),
    r: () => controls.reset(),
    c: () => controls.clear(),
    arrowup: () => controls.setSpeed(controls.speed + 1),
    arrowdown: () => controls.setSpeed(Math.max(0, controls.speed - 1)),
    "0": () => {
      if (canvasSize.w && canvasSize.h) viewport.fit(canvasSize.w, canvasSize.h, cols, rows);
    },
  });

  const currentModel = sim?.model ?? LIBRARY[currentModelId];

  const selectModel = (m: ModelSpec) => {
    setCurrentModelId(m.id);
    setModelKey((k) => k + 1);
  };

  // Rule-editor / import loads replace the live simulation without rebuilding
  // it from the library, so keep the picker's selected id in sync.
  const loadModel = (m: string | ModelSpec) => {
    controls.loadModel(m);
    setCurrentModelId(typeof m === "string" ? m : m.id);
  };
  const editorControls = { ...controls, loadModel };

  return (
    <div className="page">
      <header className="header">
        <div className="title">
          Universal <span className="title-accent">Cellular</span> Automata
        </div>
        <div className="model-pill">
          {sim ? (
            <>
              <span>{sim.model.name}</span>
              <span className="badge">{sim.model.id}</span>
            </>
          ) : (
            <span>—</span>
          )}
        </div>
      </header>

      <ErrorBoundary>
      <div className="work">
        <div className="canvas-column">
          <div className="canvas-frame">
            {sim ? (
              <Canvas
                sim={sim}
                viewport={viewport}
                mode={mode}
                gridlines={gridlines}
                onSize={handleCanvasSize}
              />
            ) : (
              <div className="empty-canvas">Loading simulation…</div>
            )}
          </div>
          <div className="control-row" style={{ gap: 10, alignItems: "center" }}>
            <label
              htmlFor="view-mode"
              style={{ fontSize: 11, color: "#94a3b8", margin: 0 }}
            >
              view mode
            </label>
            <select
              id="view-mode"
              value={mode}
              onChange={(e) => setMode((e.target.value as PaletteMode))}
              style={{
                background: "#0b1018",
                border: "1px solid #1f2a3a",
                color: "#e5eaf0",
                borderRadius: "6px",
                padding: "2px 8px",
                fontSize: 12,
                minWidth: 110,
              }}
            >
              <option value="state">state</option>
              <option value="heatmap">heatmap</option>
              <option value="density">density</option>
            </select>
            <button
              onClick={() => setGridlines((g) => !g)}
              className="ghost"
              title="Toggle gridlines"
            >
              {gridlines ? "hide grid" : "show grid"}
            </button>
            <button
              onClick={() => {
                if (canvasSize.w && canvasSize.h) viewport.fit(canvasSize.w, canvasSize.h, cols, rows);
              }}
              className="ghost"
            >
              Fit view
            </button>
          </div>
          <TransportBar controls={controls} />
        </div>

        {/* portrait: panels stack under the canvas */}
        <div className="panels">
          <StudioPanels
            controls={controls}
            editorControls={editorControls}
            currentModelId={currentModelId}
            currentModel={currentModel}
            onSelectModel={selectModel}
            viewport={viewport}
            canvasSize={canvasSize}
          />
        </div>

        {/* tablet landscape + desktop: right rail */}
        <aside className="rail">
          <div className="rail-header">Controls</div>
          <div className="panel-body" style={{ flex: 1, minHeight: 0 }}>
            <StudioPanels
              controls={controls}
              editorControls={editorControls}
              currentModelId={currentModelId}
              currentModel={currentModel}
              onSelectModel={selectModel}
              viewport={viewport}
              canvasSize={canvasSize}
            />
          </div>
        </aside>
      </div>
      </ErrorBoundary>
    </div>
  );
}

export default App;
