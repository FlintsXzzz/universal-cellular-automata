// @vitest-environment jsdom
import { act, cleanup, renderHook } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import type {
  MutableRefObject,
  PointerEvent as ReactPointerEvent,
  WheelEvent as ReactWheelEvent,
} from "react";
import { useKeyboard } from "../src/hooks/useKeyboard";
import { useSimulation } from "../src/hooks/useSimulation";
import { useViewport, type ViewportControls } from "../src/hooks/useViewport";

afterEach(() => {
  cleanup();
  document.body.innerHTML = "";
  vi.restoreAllMocks();
  vi.unstubAllGlobals();
});

function press(
  key: string,
  target: EventTarget = window,
  init: KeyboardEventInit = {},
): KeyboardEvent {
  const event = new KeyboardEvent("keydown", {
    key,
    cancelable: true,
    bubbles: true,
    ...init,
  });
  target.dispatchEvent(event);
  return event;
}

describe("useKeyboard", () => {
  it("runs the binding for the pressed key, case-insensitively, and prevents default", () => {
    const handler = vi.fn();
    renderHook(() => useKeyboard({ x: handler }));

    const event = press("X");

    expect(handler).toHaveBeenCalledTimes(1);
    expect(event.defaultPrevented).toBe(true);
  });

  it("does nothing for unbound keys", () => {
    const handler = vi.fn();
    renderHook(() => useKeyboard({ x: handler }));

    const event = press("q");

    expect(handler).not.toHaveBeenCalled();
    expect(event.defaultPrevented).toBe(false);
  });

  it.each(["input", "textarea", "select"])("ignores shortcuts typed in a %s", (tag) => {
    const handler = vi.fn();
    renderHook(() => useKeyboard({ x: handler }));
    const field = document.createElement(tag);
    document.body.appendChild(field);

    press("x", field);

    expect(handler).not.toHaveBeenCalled();
  });

  it("ignores shortcuts from contentEditable elements", () => {
    const handler = vi.fn();
    renderHook(() => useKeyboard({ x: handler }));
    const editable = document.createElement("div");
    Object.defineProperty(editable, "isContentEditable", { value: true });
    document.body.appendChild(editable);

    press("x", editable);

    expect(handler).not.toHaveBeenCalled();
  });

  it("lets Space and Enter activate a focused button instead of hijacking them", () => {
    const handler = vi.fn();
    renderHook(() => useKeyboard({ " ": handler, enter: handler }));
    const button = document.createElement("button");
    document.body.appendChild(button);

    press(" ", button);
    press("Enter", button);

    expect(handler).not.toHaveBeenCalled();
  });

  it("removes its listener on unmount", () => {
    const handler = vi.fn();
    const { unmount } = renderHook(() => useKeyboard({ x: handler }));

    unmount();
    press("x");

    expect(handler).not.toHaveBeenCalled();
  });

  it("always calls the latest bindings without re-subscribing", () => {
    const first = vi.fn();
    const second = vi.fn();
    const { rerender } = renderHook(({ bindings }) => useKeyboard(bindings), {
      initialProps: { bindings: { x: first } },
    });

    rerender({ bindings: { x: second } });
    press("x");

    expect(first).not.toHaveBeenCalled();
    expect(second).toHaveBeenCalledTimes(1);
  });
});

const SIM_OPTIONS = { shape: [6, 6], seed: 1, initialize: false };

function renderSim() {
  return renderHook(() =>
    useSimulation({ model: "game_of_life", options: SIM_OPTIONS }),
  );
}

describe("useSimulation", () => {
  it("steps, refuses negative steps, and publishes fresh statistics", () => {
    const { result } = renderSim();
    expect(result.current.sim).not.toBeNull();

    act(() => result.current.step(2));
    expect(result.current.generation).toBe(2);
    expect(result.current.stats?.generation).toBe(2);

    act(() => result.current.step(-3));
    expect(result.current.generation).toBe(2);
  });

  it("steps back only when history exists", () => {
    const { result } = renderSim();

    act(() => result.current.stepBack());
    expect(result.current.generation).toBe(0);

    act(() => result.current.step(1));
    expect(result.current.canStepBack()).toBe(true);

    act(() => result.current.stepBack());
    expect(result.current.generation).toBe(0);
  });

  it("resets, clears and randomizes through the engine", () => {
    const { result } = renderSim();

    act(() => result.current.randomize(1));
    expect(result.current.stats?.population).toBeGreaterThan(0);

    act(() => result.current.randomize(0));
    expect(result.current.stats?.population).toBe(0);

    act(() => result.current.step(3));
    act(() => result.current.reset());
    expect(result.current.generation).toBe(0);
    expect(result.current.canStepBack()).toBe(false);
  });

  it("snapshots before placing a pattern so it can be undone", () => {
    const { result } = renderSim();

    act(() => result.current.placePattern([[1, 1], [2, 2]], 1));

    expect(result.current.sim?.grid.get([1, 1])).toBe(1);
    expect(result.current.sim?.grid.get([2, 2])).toBe(1);
    expect(result.current.canStepBack()).toBe(true);
  });

  it("loads a new model and stops playback", () => {
    vi.stubGlobal("requestAnimationFrame", vi.fn(() => 1));
    vi.stubGlobal("cancelAnimationFrame", vi.fn());
    const { result } = renderSim();

    act(() => result.current.step(2));
    act(() => result.current.setPlaying(true));
    expect(result.current.playing).toBe(true);

    const model = result.current.sim!.model;
    act(() => result.current.loadModel(model));

    expect(result.current.playing).toBe(false);
    expect(result.current.generation).toBe(0);
  });

  it("advances at the configured rate inside the rAF loop", () => {
    const frames: FrameRequestCallback[] = [];
    const cancel = vi.fn();
    vi.stubGlobal(
      "requestAnimationFrame",
      vi.fn((cb: FrameRequestCallback) => {
        frames.push(cb);
        return frames.length;
      }),
    );
    vi.stubGlobal("cancelAnimationFrame", cancel);
    const { result } = renderSim();

    act(() => result.current.setPlaying(true));
    expect(frames).toHaveLength(1);

    act(() => frames.shift()!(100)); // first frame only initialises the clock
    act(() => frames.shift()!(1100)); // 1000 ms at the default 6 steps/s
    expect(result.current.generation).toBe(6);

    act(() => result.current.setPlaying(false));
    expect(cancel).toHaveBeenCalled();
  });
});

function attachCanvas(result: { current: ViewportControls }): HTMLCanvasElement {
  const canvas = document.createElement("canvas");
  canvas.getBoundingClientRect = () =>
    ({
      left: 0,
      top: 0,
      right: 100,
      bottom: 100,
      width: 100,
      height: 100,
      x: 0,
      y: 0,
      toJSON: () => ({}),
    }) as DOMRect;
  (result.current.canvasRef as MutableRefObject<HTMLCanvasElement | null>).current =
    canvas;
  return canvas;
}

function pointer(init: {
  clientX: number;
  clientY: number;
  pointerId?: number;
}): ReactPointerEvent {
  return {
    ...init,
    pointerId: init.pointerId ?? 1,
    currentTarget: { setPointerCapture: vi.fn() },
  } as unknown as ReactPointerEvent;
}

describe("useViewport", () => {
  it("fits the grid to the canvas", () => {
    const { result } = renderHook(() => useViewport(10, 10));
    attachCanvas(result);

    act(() => result.current.fit(100, 100, 10, 10));

    expect(result.current.transform).toEqual({ scale: 8, offsetX: 10, offsetY: 10 });
  });

  it("pans after the drag threshold and does not select on a drag", () => {
    const { result } = renderHook(() => useViewport(10, 10));
    attachCanvas(result);
    act(() => result.current.fit(100, 100, 10, 10));

    act(() =>
      result.current.bind.onPointerDown(pointer({ clientX: 10, clientY: 10 })),
    );
    act(() =>
      result.current.bind.onPointerMove(pointer({ clientX: 20, clientY: 10 })),
    );

    expect(result.current.transform.offsetX).toBe(20);

    act(() =>
      result.current.bind.onPointerUp(pointer({ clientX: 20, clientY: 10 })),
    );
    expect(result.current.selected).toBeNull();
  });

  it("selects a cell on a click and tracks hover", () => {
    const { result } = renderHook(() => useViewport(10, 10));
    attachCanvas(result);
    act(() => result.current.fit(100, 100, 10, 10));

    act(() =>
      result.current.bind.onPointerDown(pointer({ clientX: 30, clientY: 30 })),
    );
    act(() =>
      result.current.bind.onPointerUp(pointer({ clientX: 30, clientY: 30 })),
    );
    expect(result.current.selected).toEqual({ col: 2, row: 2 });

    act(() =>
      result.current.bind.onPointerMove(pointer({ clientX: 12, clientY: 12 })),
    );
    expect(result.current.hover).toEqual({ col: 0, row: 0 });
  });

  it("zooms on wheel anchored at the pointer", () => {
    const { result } = renderHook(() => useViewport(10, 10));
    attachCanvas(result);
    act(() => result.current.fit(100, 100, 10, 10));
    const preventDefault = vi.fn();
    const wheel = {
      clientX: 50,
      clientY: 50,
      deltaY: -100,
      preventDefault,
    } as unknown as ReactWheelEvent;

    act(() => result.current.bind.onWheel(wheel));

    expect(preventDefault).toHaveBeenCalled();
    expect(result.current.transform.scale).toBeGreaterThan(8);
  });

  it("pinches with two pointers", () => {
    const { result } = renderHook(() => useViewport(10, 10));
    attachCanvas(result);
    act(() => result.current.fit(100, 100, 10, 10));

    act(() =>
      result.current.bind.onPointerDown(
        pointer({ clientX: 10, clientY: 10, pointerId: 1 }),
      ),
    );
    act(() =>
      result.current.bind.onPointerDown(
        pointer({ clientX: 30, clientY: 10, pointerId: 2 }),
      ),
    );
    act(() =>
      result.current.bind.onPointerMove(
        pointer({ clientX: 50, clientY: 10, pointerId: 2 }),
      ),
    );

    expect(result.current.transform.scale).toBe(16);
  });
});
