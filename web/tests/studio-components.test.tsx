// @vitest-environment jsdom
import { afterEach, describe, expect, it, vi } from "vitest";
import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import "@testing-library/jest-dom/vitest";
import { App } from "../src/App";
import { ImportExport } from "../src/components/ImportExport";
import { ModelPicker } from "../src/components/ModelPicker";
import { Simulation } from "../src/simulation/simulation";
import type { SimulationControls } from "../src/hooks/useSimulation";

afterEach(() => {
  cleanup();
  vi.restoreAllMocks();
  vi.unstubAllGlobals();
});

function makeControls(loadModel = vi.fn()): SimulationControls {
  const sim = new Simulation("game_of_life", { shape: [5, 5], initialize: false });
  return {
    sim,
    stats: sim.statistics(),
    generation: 0,
    playing: false,
    speed: 6,
    setSpeed: vi.fn(),
    setPlaying: vi.fn(),
    togglePlay: vi.fn(),
    step: vi.fn(),
    stepBack: vi.fn(),
    reset: vi.fn(),
    clear: vi.fn(),
    randomize: vi.fn(),
    placePattern: vi.fn(),
    canStepBack: () => false,
    loadModel,
  };
}

describe("ImportExport", () => {
  it("reports invalid JSON inline", async () => {
    const { container } = render(<ImportExport controls={makeControls()} />);
    const input = container.querySelector('input[type="file"]') as HTMLInputElement;
    const file = new File(["{oops"], "bad.json", { type: "application/json" });
    fireEvent.change(input, { target: { files: [file] } });
    expect(await screen.findByText("Invalid JSON file.")).toBeInTheDocument();
  });

  it("loads a valid model through the controls", async () => {
    const loadModel = vi.fn();
    const { container } = render(<ImportExport controls={makeControls(loadModel)} />);
    const model = new Simulation("game_of_life", {
      shape: [3, 3],
      initialize: false,
    }).model;
    const input = container.querySelector('input[type="file"]') as HTMLInputElement;
    const file = new File([JSON.stringify(model)], "model.json", {
      type: "application/json",
    });
    fireEvent.change(input, { target: { files: [file] } });
    await waitFor(() => expect(loadModel).toHaveBeenCalledTimes(1));
    expect(loadModel.mock.calls[0][0].id).toBe("game_of_life");
  });
});

describe("ModelPicker", () => {
  it("renders all 20 models grouped by category", () => {
    const { container } = render(
      <ModelPicker onLoad={vi.fn()} currentId="game_of_life" />,
    );
    expect(container.querySelectorAll(".model-item")).toHaveLength(20);
    expect(screen.getByText("Classical")).toBeInTheDocument();
    expect(screen.getByText("Elementary (1D)")).toBeInTheDocument();
  });

  it("loads the clicked model and marks the current one", () => {
    const onLoad = vi.fn();
    const { container } = render(
      <ModelPicker onLoad={onLoad} currentId="game_of_life" />,
    );
    const selected = container.querySelectorAll(".model-item.selected");
    expect(selected).toHaveLength(1);
    fireEvent.click(screen.getByText("HighLife"));
    expect(onLoad).toHaveBeenCalledTimes(1);
    expect(onLoad.mock.calls[0][0].id).toBe("highlife");
  });
});

describe("App", () => {
  it("mounts the full studio shell", () => {
    vi.stubGlobal("requestAnimationFrame", () => 1);
    vi.stubGlobal("cancelAnimationFrame", () => {});
    vi.stubGlobal(
      "ResizeObserver",
      class {
        observe() {}
        unobserve() {}
        disconnect() {}
      },
    );
    vi.spyOn(HTMLCanvasElement.prototype, "getContext").mockReturnValue(null);
    Object.defineProperty(HTMLCanvasElement.prototype, "clientWidth", {
      configurable: true,
      value: 800,
    });
    Object.defineProperty(HTMLCanvasElement.prototype, "clientHeight", {
      configurable: true,
      value: 600,
    });

    const { container } = render(<App />);
    expect(container.textContent).toContain("Universal");
    expect(screen.getAllByText("Conway's Game of Life").length).toBeGreaterThan(0);
    expect(screen.getAllByText("Models").length).toBeGreaterThan(0);
  });
});
