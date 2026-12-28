/**
 * Pan / zoom / select gestures for the grid canvas.
 *
 * Mouse and touch are unified through Pointer Events. The canvas element must
 * have `touch-action: none`. The live transform is kept in a ref so the
 * canvas can paint every frame without React re-rendering; a React state
 * mirror is returned for components that need it during render.
 */

import { useCallback, useRef, useState } from "react";
import { Transform, fitTransform, pan, screenToCell, zoomAt } from "../rendering/viewport";
import type { ViewportSpec } from "../rendering/viewport";

// Stable default so the returned callbacks do not change identity every render.
const EMPTY_SPEC: ViewportSpec = {};

interface PointerEntry {
  id: number;
  sx: number; // screen x (css px, relative to canvas)
  sy: number;
}

interface DragState {
  started: boolean;
  sx: number;
  sy: number;
  t: Transform;
  // pinch tracking (only when two+ pointers are down)
  midX: number;
  midY: number;
  dist: number;
}

export interface ViewportControls {
  transform: Transform;
  transformRef: React.MutableRefObject<Transform>;
  canvasRef: React.RefObject<HTMLCanvasElement | null>;
  selected: { col: number; row: number } | null;
  hover: { col: number; row: number } | null;
  setSelected: (cell: { col: number; row: number } | null) => void;
  fit: (canvasW: number, canvasH: number, cols: number, rows: number) => void;
  zoomAt: (factor: number, sx: number, sy: number) => void;
  bind: {
    onPointerDown: (e: React.PointerEvent) => void;
    onPointerMove: (e: React.PointerEvent) => void;
    onPointerUp: (e: React.PointerEvent) => void;
    onPointerCancel: (e: React.PointerEvent) => void;
    onWheel: (e: React.WheelEvent) => void;
  };
}

export function useViewport(
  cols: number,
  rows: number,
  spec: ViewportSpec = EMPTY_SPEC,
): ViewportControls {
  const [transform, setTransform] = useState<Transform>({
    scale: 1,
    offsetX: 0,
    offsetY: 0,
  });
  const transformRef = useRef(transform);
  const [selected, setSelected] = useState<{ col: number; row: number } | null>(null);
  const [hover, setHover] = useState<{ col: number; row: number } | null>(null);

  transformRef.current = transform;

  const pointers = useRef<Map<number, PointerEntry>>(new Map());
  const dragRef = useRef<DragState | null>(null);
  const canvasRef = useRef<HTMLCanvasElement | null>(null);

  const setTransformBoth = useCallback((t: Transform) => {
    transformRef.current = t;
    setTransform(t);
  }, []);

  const canvasRect = useCallback((): DOMRect | null => {
    if (!canvasRef.current) return null;
    return canvasRef.current.getBoundingClientRect();
  }, []);

  const screenPos = useCallback(
    (e: { clientX: number; clientY: number }): { x: number; y: number } | null => {
      const rect = canvasRect();
      if (!rect) return null;
      return { x: e.clientX - rect.left, y: e.clientY - rect.top };
    },
    [canvasRect],
  );

  const cellAt = useCallback(
    (sx: number, sy: number) => {
      const t = transformRef.current;
      return screenToCell(sx, sy, cols, rows, t);
    },
    [cols, rows],
  );

  const fit = useCallback(
    (canvasW: number, canvasH: number, c: number, r: number) => {
      setTransformBoth(fitTransform(canvasW, canvasH, c, r, spec));
    },
    [spec],
  );

  const zoomAtFn = useCallback(
    (factor: number, sx: number, sy: number) => {
      setTransform((t) => zoomAt(t, sx, sy, factor, spec));
    },
    [spec],
  );

  const onPointerDown = useCallback((e: React.PointerEvent) => {
    const pos = screenPos(e);
    if (!pos) return;
    e.currentTarget.setPointerCapture(e.pointerId);
    pointers.current.set(e.pointerId, { id: e.pointerId, sx: pos.x, sy: pos.y });
    if (pointers.current.size === 1) {
      dragRef.current = {
        started: false,
        sx: pos.x,
        sy: pos.y,
        t: transformRef.current,
        midX: pos.x,
        midY: pos.y,
        dist: 0,
      };
    } else if (pointers.current.size === 2 && dragRef.current) {
      // Second finger: start the pinch from the current separation so the
      // first move is a factor of 1, not a jump.
      const entries = Array.from(pointers.current.values());
      const [p0, p1] = entries;
      dragRef.current.dist = Math.hypot(p1.sx - p0.sx, p1.sy - p0.sy);
      dragRef.current.midX = (p0.sx + p1.sx) / 2;
      dragRef.current.midY = (p0.sy + p1.sy) / 2;
    }
    setHover(null);
  }, [screenPos]);

  const onPointerMove = useCallback((e: React.PointerEvent) => {
    const pos = screenPos(e);
    if (!pos) return;
    pointers.current.set(e.pointerId, { id: e.pointerId, sx: pos.x, sy: pos.y });

    if (pointers.current.size >= 2) {
      const entries = Array.from(pointers.current.values());
      const p0 = entries[0];
      const p1 = entries[1];
      const midX = (p0.sx + p1.sx) / 2;
      const midY = (p0.sy + p1.sy) / 2;
      const dist = Math.hypot(p1.sx - p0.sx, p1.sy - p0.sy);
      const drag = dragRef.current;
      if (drag) {
        const factor = dist / Math.max(1, drag.dist);
        const zoomed = zoomAt(transformRef.current, midX, midY, factor, spec);
        setTransformBoth(pan(zoomed, midX - drag.midX, midY - drag.midY));
        drag.midX = midX;
        drag.midY = midY;
        drag.dist = dist;
      } else {
        dragRef.current = {
          started: true,
          sx: pos.x,
          sy: pos.y,
          t: transformRef.current,
          midX,
          midY,
          dist,
        };
      }
      setHover(null);
      return;
    }

    // single pointer
    const drag = dragRef.current;
    if (drag && !drag.started) {
      const dx = pos.x - drag.sx;
      const dy = pos.y - drag.sy;
      if (Math.abs(dx) > 6 || Math.abs(dy) > 6) {
        drag.started = true;
      }
    }
    if (drag && drag.started) {
      setTransformBoth(pan(drag.t, pos.x - drag.sx, pos.y - drag.sy));
      setHover(null);
    } else {
      const c = cellAt(pos.x, pos.y);
      setHover(c ?? null);
    }
  }, [screenPos, cellAt, spec]);

  const endGesture = useCallback((e: React.PointerEvent) => {
    pointers.current.delete(e.pointerId);
    const drag = dragRef.current;
    dragRef.current = null;
    if (pointers.current.size === 0 && drag && !drag.started) {
      const pos = screenPos(e);
      if (pos) {
        const c = cellAt(pos.x, pos.y);
        if (c) setSelected(c);
      }
    }
    setHover(null);
  }, [screenPos, cellAt]);

  const onPointerUp = useCallback(endGesture, [endGesture]);
  const onPointerCancel = useCallback(endGesture, [endGesture]);

  const onWheel = useCallback(
    (e: React.WheelEvent) => {
      e.preventDefault();
      const pos = screenPos(e);
      if (!pos) return;
      const factor = Math.exp(-e.deltaY * 0.001);
      zoomAtFn(factor, pos.x, pos.y);
      setHover(null);
    },
    [screenPos, zoomAtFn],
  );

  return {
    transform,
    transformRef,
    canvasRef,
    selected,
    hover,
    setSelected,
    fit,
    zoomAt: zoomAtFn,
    bind: {
      onPointerDown,
      onPointerMove,
      onPointerUp,
      onPointerCancel,
      onWheel,
    },
  };
}
