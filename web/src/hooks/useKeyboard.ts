/**
 * Keyboard shortcuts. Bindings are keyed by `e.key.toLowerCase()`.
 * Shortcuts are ignored while focus is inside an input, textarea, select or
 * any contentEditable element so typing in panels is never hijacked.
 */

import { useCallback, useEffect, useRef } from "react";

export type KeyboardBindings = Record<string, (e: KeyboardEvent) => void>;

function isIgnoredTarget(target: EventTarget | null): boolean {
  if (!(target instanceof HTMLElement)) return false;
  const tag = target.tagName;
  if (
    tag === "INPUT" ||
    tag === "TEXTAREA" ||
    tag === "SELECT" ||
    target.isContentEditable
  ) {
    return true;
  }
  return false;
}

export function useKeyboard(bindings: KeyboardBindings): void {
  const bindingsRef = useRef(bindings);
  bindingsRef.current = bindings;

  const handle = useCallback(
    (e: KeyboardEvent) => {
      if (isIgnoredTarget(e.target)) return;
      // Let Space/Enter activate a focused button instead of hijacking it.
      if (
        e.target instanceof HTMLElement &&
        e.target.tagName === "BUTTON" &&
        (e.key === " " || e.key === "Enter")
      ) {
        return;
      }
      const fn = bindingsRef.current[e.key.toLowerCase()];
      if (fn) {
        e.preventDefault();
        fn(e);
      }
    },
    [],
  );

  useEffect(() => {
    window.addEventListener("keydown", handle);
    return () => window.removeEventListener("keydown", handle);
  }, [handle]);
}
