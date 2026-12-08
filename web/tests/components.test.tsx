// @vitest-environment jsdom
import { afterEach, describe, expect, it, vi } from "vitest";
import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import "@testing-library/jest-dom/vitest";
import { RuleEditor } from "../src/components/RuleEditor";
import { TransportBar } from "../src/components/TransportBar";
import { StatisticsPanel } from "../src/components/StatisticsPanel";
import { Simulation } from "../src/simulation/simulation";
import type { SimulationControls } from "../src/hooks/useSimulation";

afterEach(cleanup);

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

describe("RuleEditor input handling", () => {
  it("surfaces invalid list tokens instead of silently dropping them", () => {
    render(<RuleEditor controls={makeControls()} />);
    fireEvent.change(screen.getByLabelText("birth"), {
      target: { value: "3, x, 5" },
    });
    expect(
      screen.getByText(/birth: expected comma-separated integers/),
    ).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Apply model" })).toBeDisabled();
  });

  it("keeps a valid list edit", () => {
    render(<RuleEditor controls={makeControls()} />);
    const birth = screen.getByLabelText("birth");
    fireEvent.change(birth, { target: { value: "2, 3" } });
    expect(birth).toHaveValue("2, 3");
    expect(screen.queryByText(/expected comma-separated/)).not.toBeInTheDocument();
  });

  it("revert restores the model and clears the parse error", () => {
    render(<RuleEditor controls={makeControls()} />);
    fireEvent.change(screen.getByLabelText("survival"), {
      target: { value: "oops" },
    });
    expect(screen.getByText(/survival: expected/)).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: "Revert" }));
    expect(screen.queryByText(/survival: expected/)).not.toBeInTheDocument();
    expect(screen.getByLabelText("survival")).toHaveValue("2,3");
  });
});

describe("TransportBar", () => {
  it("exposes labelled transport buttons and the speed control", () => {
    render(<TransportBar controls={makeControls()} />);
    expect(screen.getByRole("button", { name: "Play" })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Stop" })).toBeInTheDocument();
    expect(screen.getByLabelText("speed")).toBeInTheDocument();
  });
});

describe("StatisticsPanel", () => {
  it("renders the published statistics", () => {
    const sim = new Simulation("game_of_life", { shape: [4, 4], initialize: false });
    render(<StatisticsPanel stats={sim.statistics()} sim={sim} cellCount={16} />);
    expect(screen.getByText("population")).toBeInTheDocument();
    expect(screen.getByText("density")).toBeInTheDocument();
  });

  it("does not crash when ResizeObserver is unavailable", () => {
    const sim = new Simulation("game_of_life", { shape: [4, 4], initialize: false });
    render(<StatisticsPanel stats={sim.statistics()} sim={sim} cellCount={16} />);
    expect(screen.getByText("Population over time")).toBeInTheDocument();
  });

  it("redraws the sparkline when the container resizes", () => {
    let trigger: (() => void) | null = null;
    class FakeResizeObserver {
      constructor(cb: ResizeObserverCallback) {
        trigger = () => cb([], this as unknown as ResizeObserver);
      }
      observe() {}
      unobserve() {}
      disconnect() {}
    }
    vi.stubGlobal("ResizeObserver", FakeResizeObserver);
    const clearRect = vi.fn();
    const ctx = {
      clearRect,
      beginPath: vi.fn(),
      stroke: vi.fn(),
      moveTo: vi.fn(),
      lineTo: vi.fn(),
    };
    const ctxSpy = vi
      .spyOn(HTMLCanvasElement.prototype, "getContext")
      .mockReturnValue(ctx as unknown as CanvasRenderingContext2D);
    Object.defineProperty(HTMLCanvasElement.prototype, "clientWidth", {
      configurable: true,
      value: 100,
    });
    Object.defineProperty(HTMLCanvasElement.prototype, "clientHeight", {
      configurable: true,
      value: 30,
    });

    const sim = new Simulation("game_of_life", { shape: [4, 4], initialize: false });
    const stats = sim.statistics();
    const { rerender } = render(
      <StatisticsPanel stats={stats} sim={sim} cellCount={16} />,
    );
    rerender(
      <StatisticsPanel
        stats={{ ...stats, generation: 1, population: 1 }}
        sim={sim}
        cellCount={16}
      />,
    );
    clearRect.mockClear();
    (trigger as unknown as (() => void) | null)?.();
    expect(clearRect).toHaveBeenCalled();

    ctxSpy.mockRestore();
    vi.unstubAllGlobals();
  });
});
