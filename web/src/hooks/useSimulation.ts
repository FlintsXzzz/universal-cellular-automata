/**
 * owns one Simulation and drives a requestAnimationFrame step loop whose
 * rate (steps per second) is independent of the repaint rate.
 *
 * The simulation instance lives in a ref and is never recreated on a plain
 * re-render; it is only torn down and rebuilt when the `key` dependency
 * changes (e.g. a new model was selected). The rAF loop is cancelled on
 * unmount.
 */

import { useCallback, useEffect, useRef, useState } from "react";
import { Simulation, type SimulationOptions } from "../simulation/simulation";
import type { ModelSpec, Statistics } from "../simulation/types";

export interface SimulationControls {
  sim: Simulation | null;
  stats: Statistics | null;
  generation: number;
  playing: boolean;
  speed: number; // steps per second
  setSpeed: (sps: number) => void;
  setPlaying: (playing: boolean) => void;
  togglePlay: () => void;
  step: (n?: number) => void;
  stepBack: () => void;
  reset: () => void;
  clear: () => void;
  randomize: (density?: number) => void;
  placePattern: (cells: Array<[number, number]>, value?: number) => void;
  canStepBack: () => boolean;
  loadModel: (model: string | ModelSpec) => void;
}

export function useSimulation({
  model,
  key = 0,
  options = {},
}: {
  model: string | ModelSpec;
  key?: number;
  options?: SimulationOptions;
}): SimulationControls {
  const simRef = useRef<Simulation | null>(null);
  const statsRef = useRef<Statistics | null>(null);
  const [stats, setStats] = useState<Statistics | null>(null);
  const [playing, setPlaying] = useState(false);
  const [speed, setSpeed] = useState(6);

  const rafRef = useRef<ReturnType<typeof requestAnimationFrame> | null>(null);
  const accRef = useRef(0);
  const lastRef = useRef(0);

  const publish = useCallback(() => {
    const sim = simRef.current;
    if (!sim) return;
    const st = sim.statistics();
    statsRef.current = st;
    setStats(st);
  }, []);

  // Create / rebuild the simulation only when the key changes.
  useEffect(() => {
    const sim = new Simulation(model, { ...options, initialize: true });
    simRef.current = sim;
    const st = sim.statistics();
    statsRef.current = st;
    setStats(st);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [key]);

  const step = useCallback(
    (n = 1) => {
      const sim = simRef.current;
      if (!sim) return;
      sim.step(Math.max(0, Math.trunc(n)));
      publish();
    },
    [publish],
  );

  const stepBack = useCallback(() => {
    const sim = simRef.current;
    if (!sim || !sim.canStepBack()) return;
    sim.stepBack();
    publish();
  }, [publish]);

  const reset = useCallback(() => {
    const sim = simRef.current;
    if (!sim) return;
    sim.reset();
    publish();
  }, [publish]);

  const clear = useCallback(() => {
    const sim = simRef.current;
    if (!sim) return;
    sim.clear();
    publish();
  }, [publish]);

  const randomize = useCallback(
    (density = 0.3) => {
      const sim = simRef.current;
      if (!sim) return;
      sim.randomize(density);
      publish();
    },
    [publish],
  );

  const placePattern = useCallback(
    (cells: Array<[number, number]>, value = 1) => {
      const sim = simRef.current;
      if (!sim) return;
      sim.snapshot();
      for (const [row, col] of cells) sim.grid.set([row, col], value);
      publish();
    },
    [publish],
  );

  const loadModel = useCallback((next: string | ModelSpec) => {
    const sim = new Simulation(next, { ...options, initialize: true });
    simRef.current = sim;
    const st = sim.statistics();
    statsRef.current = st;
    setStats(st);
    setPlaying(false);
  }, [options]);

  // Step loop: advances the simulation at `speed` steps per second, independent
  // of the display refresh rate. Canvas paints on its own rAF.
  useEffect(() => {
    if (!playing) {
      if (rafRef.current) cancelAnimationFrame(rafRef.current);
      rafRef.current = null;
      accRef.current = 0;
      lastRef.current = 0;
      return;
    }
    const sim = simRef.current;
    if (!sim) return;
    const interval = 1000 / Math.max(0.1, speed);
    let spiralGuard = 0;
    const loop = (now: number) => {
      if (lastRef.current === 0) lastRef.current = now;
      const dt = now - lastRef.current;
      lastRef.current = now;
      accRef.current += dt;
      let stepped = 0;
      while (accRef.current >= interval) {
        sim.step();
        accRef.current -= interval;
        stepped++;
        spiralGuard++;
        if (spiralGuard > 120) {
          accRef.current = 0;
          spiralGuard = 0;
        }
      }
      if (stepped > 0) publish();
      rafRef.current = requestAnimationFrame(loop);
    };
    rafRef.current = requestAnimationFrame(loop);
    return () => {
      if (rafRef.current) cancelAnimationFrame(rafRef.current);
      rafRef.current = null;
    };
  }, [playing, speed, publish]);

  return {
    sim: simRef.current,
    stats,
    generation: simRef.current?.generation ?? 0,
    playing,
    speed,
    setSpeed,
    setPlaying,
    togglePlay: useCallback(() => setPlaying((p) => !p), []),
    step,
    stepBack,
    reset,
    clear,
    randomize,
    placePattern,
    canStepBack: useCallback(() => simRef.current?.canStepBack() ?? false, []),
    loadModel,
  };
}
