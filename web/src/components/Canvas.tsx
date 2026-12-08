/**
 * The grid canvas: the hero of the studio.
 *
 * Self-paints on its own requestAnimationFrame loop so the display refresh
 * rate is independent of the simulation step rate. Reads the live grid and
 * transform from refs so a step never forces a React re-render of this
 * component. Returns the canvas element itself so the parent lays it out.
 */

import { useCallback, useEffect, useRef } from "react";
import { renderGrid } from "../rendering/renderer";
import { PaletteMode } from "../rendering/palette";
import type { Simulation } from "../simulation/simulation";
import type { ViewportControls } from "../hooks/useViewport";

interface CanvasProps {
  sim: Simulation | null;
  viewport: ViewportControls;
  mode: PaletteMode;
  gridlines: boolean;
  onSize: (w: number, h: number) => void;
}

export function Canvas({ sim, viewport, mode, gridlines, onSize }: CanvasProps) {
  const canvasRef = viewport.canvasRef;
  const transformRef = viewport.transformRef;
  const selectedRef = useRef(viewport.selected);
  selectedRef.current = viewport.selected;
  const hoverRef = useRef(viewport.hover);
  hoverRef.current = viewport.hover;

  const resize = useCallback(() => {
    const canvas = canvasRef.current;
    if (!canvas || !sim) return;
    const dpr = Math.max(1, window.devicePixelRatio || 1);
    const cssW = canvas.clientWidth;
    const cssH = canvas.clientHeight;
    if (cssW === 0 || cssH === 0) return;
    canvas.width = Math.floor(cssW * dpr);
    canvas.height = Math.floor(cssH * dpr);
    const c = sim.grid.dims >= 2 ? sim.grid.shape[1] : sim.grid.shape[0];
    const r = sim.grid.dims >= 2 ? sim.grid.shape[0] : 1;
    viewport.fit(cssW, cssH, c, r);
    onSize(cssW, cssH);
  }, [sim, viewport.fit, onSize]);

  useEffect(() => {
    resize();
    window.addEventListener("resize", resize);
    return () => window.removeEventListener("resize", resize);
  }, [resize]);

  useEffect(() => {
    if (!sim) return;
    let raf: ReturnType<typeof requestAnimationFrame> | null = null;
    const paint = () => {
      const canvas = canvasRef.current;
      if (!canvas) {
        raf = requestAnimationFrame(paint);
        return;
      }
      const ctx = canvas.getContext("2d");
      if (!ctx) {
        raf = requestAnimationFrame(paint);
        return;
      }
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      const dpr = Math.max(1, window.devicePixelRatio || 1);
      const t = transformRef.current;
      renderGrid(ctx, sim.grid, t, dpr, {
        mode,
        nStates: sim.states,
        showGridlines: gridlines,
        selection: selectedRef.current,
        hover: hoverRef.current,
      });
      raf = requestAnimationFrame(paint);
    };
    raf = requestAnimationFrame(paint);
    return () => {
      if (raf) cancelAnimationFrame(raf);
    };
  }, [sim, mode, gridlines]);

  return (
    <canvas
      ref={canvasRef}
      tabIndex={0}
      role="img"
      aria-label="Cellular automaton grid"
      {...viewport.bind}
      style={{
        display: "block",
        width: "100%",
        height: "100%",
        background: "#06080e",
        touchAction: "none",
      }}
    />
  );
}
