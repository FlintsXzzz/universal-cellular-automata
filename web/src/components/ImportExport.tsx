/**
 * Import / export: model JSON, grid frame JSON. Import validates through
 * validateModel and reports errors inline — never throws unhandled.
 */

import { useCallback, useState } from "react";
import { validateModel } from "../simulation/spec";
import type { SpecError } from "../simulation/errors";
import type { SimulationControls } from "../hooks/useSimulation";

interface ImportExportProps {
  controls: SimulationControls;
}

function download(filename: string, text: string): void {
  const blob = new Blob([text], { type: "application/json" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  document.body.removeChild(a);
  URL.revokeObjectURL(url);
}

export function ImportExport({ controls }: ImportExportProps) {
  const sim = controls.sim;
  const [importError, setImportError] = useState<string | null>(null);

  const exportModel = useCallback(() => {
    if (!sim) return;
    download(`uca_${sim.id}.json`, JSON.stringify(sim.model, null, 2));
  }, [sim]);

  const exportGrid = useCallback(() => {
    if (!sim) return;
    download(`uca_${sim.id}_gen${sim.generation}.json`, JSON.stringify(sim.toDict(), null, 2));
  }, [sim]);

  const handleImport = useCallback(
    (e: React.ChangeEvent<HTMLInputElement>) => {
      setImportError(null);
      const file = e.target.files?.[0];
      if (!file) return;
      const reader = new FileReader();
      reader.onload = () => {
        try {
          const raw = JSON.parse(String(reader.result));
          const spec = validateModel(raw);
          controls.loadModel(spec);
        } catch (err) {
          if (err instanceof SyntaxError) {
            setImportError("Invalid JSON file.");
          } else if (err instanceof Error && "asDict" in err) {
            const e = err as unknown as SpecError;
            setImportError(`error[${e.code}]${e.path ? ` (at ${e.path})` : ""}: ${e.message}`);
          } else {
            setImportError("Failed to import model.");
          }
        }
      };
      reader.onerror = () => setImportError("Could not read the file.");
      reader.readAsText(file);
      e.target.value = "";
    },
    [controls],
  );

  return (
    <div className="panel">
      <div className="panel-header">
        <span className="panel-title">Import / export</span>
      </div>
      <div className="panel-body">
        <div className="section">
          <div className="section-title">Export</div>
          <div className="control-row" style={{ gap: 8, flexDirection: "column" }}>
            <button onClick={exportModel} disabled={!sim}>Download model JSON</button>
            <button onClick={exportGrid} disabled={!sim}>Download grid frame JSON</button>
            <div className="hint">Grid frame includes model id, shape, dtype, generation and cell data.</div>
          </div>
        </div>

        <div className="section">
          <div className="section-title">Import model</div>
          <div className="control-row" style={{ gap: 8, flexDirection: "column" }}>
            <input
              type="file"
              accept=".json"
              className="file-input"
              onChange={handleImport}
            />
            <div className="hint">A valid model JSON replaces the current simulation.</div>
          </div>
        </div>

        {importError && (
          <div className="error-inline">{importError}</div>
        )}
      </div>
    </div>
  );
}
