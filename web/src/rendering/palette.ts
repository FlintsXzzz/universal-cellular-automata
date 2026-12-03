/**
 * Colour palettes for cell rendering.
 *
 * The discrete scheme mirrors python/uca_engine/visualization/colormap.py:
 * golden-angle HSL wheel (hue step 137.508°, s=0.85, l=0.5) keyed on the
 * state index, so the palette is deterministic and identical to the Python
 * engine's `state_palette`. State 0 is the empty/dead cell and renders
 * transparent so the canvas background shows through.
 *
 * The continuous scheme is the same viridis-like 10-control-colour ramp the
 * Python engine uses, interpolated linearly and baked into a 256-entry LUT.
 */

export type PaletteMode = "state" | "heatmap" | "density";

export interface RGBA {
  r: number;
  g: number;
  b: number;
  a: number;
}

const HUE_STEP = 137.508;
const SATURATION = 0.85;
const LIGHTNESS = 0.5;

// Accent colour used sparingly (density ramp + UI). Near-black neutral bg is
// #090c14; this cyan keeps the instrument look without gradients/chrome.
export const ACCENT = { r: 34, g: 211, b: 238 };

const DEAD: RGBA = { r: 0, g: 0, b: 0, a: 0 };

// Viridis-like control colours (RGB in [0,1]) from colormap.py.
const VIRIDIS_CONTROL = [
  [0.267004, 0.004874, 0.329415],
  [0.282623, 0.140926, 0.457517],
  [0.253935, 0.265254, 0.529983],
  [0.206756, 0.371758, 0.553117],
  [0.163625, 0.471133, 0.558148],
  [0.127568, 0.566949, 0.550556],
  [0.134696, 0.658636, 0.517649],
  [0.267005, 0.738298, 0.440759],
  [0.478633, 0.821706, 0.313538],
  [0.741388, 0.873449, 0.149561],
  [0.940015, 0.975158, 0.131579],
];

const LUT_SIZE = 256;
const VIRIDIS_LUT = new Uint8ClampedArray(LUT_SIZE * 3);
for (let i = 0; i < LUT_SIZE; i++) {
  const t = i / (LUT_SIZE - 1);
  const c = viridisInterpolate(t);
  VIRIDIS_LUT[i * 3] = c[0] * 255;
  VIRIDIS_LUT[i * 3 + 1] = c[1] * 255;
  VIRIDIS_LUT[i * 3 + 2] = c[2] * 255;
}

function hslToRgb(h: number, s: number, l: number): [number, number, number] {
  const hue = ((h % 360) + 360) % 360;
  const hi = Math.floor(hue / 60) % 6;
  const f = hue / 60 - Math.floor(hue / 60);
  const c = (1 - Math.abs(2 * l - 1)) * s;
  const x = c * (1 - Math.abs(((f * 2) % 2) - 1));
  const m = l - c / 2;
  let r = 0,
    g = 0,
    b = 0;
  switch (hi) {
    case 0:
      (r = c), (g = x), (b = 0);
      break;
    case 1:
      (r = x), (g = c), (b = 0);
      break;
    case 2:
      (r = 0), (g = c), (b = x);
      break;
    case 3:
      (r = 0), (g = x), (b = c);
      break;
    case 4:
      (r = x), (g = 0), (b = c);
      break;
    case 5:
      (r = c), (g = 0), (b = x);
      break;
  }
  return [r + m, g + m, b + m];
}

function viridisInterpolate(t: number): [number, number, number] {
  const tt = Math.max(0, Math.min(1, t));
  const n = VIRIDIS_CONTROL.length;
  const pos = tt * (n - 1);
  const i = Math.min(Math.floor(pos), n - 2);
  const f = pos - i;
  const a = VIRIDIS_CONTROL[i];
  const b = VIRIDIS_CONTROL[i + 1];
  return [
    a[0] + (b[0] - a[0]) * f,
    a[1] + (b[1] - a[1]) * f,
    a[2] + (b[2] - a[2]) * f,
  ];
}

function clamp01(v: number): number {
  return Math.max(0, Math.min(1, v));
}

function toByte(v: number): number {
  return Math.round(Math.max(0, Math.min(255, v)));
}

/**
 * Colour for a single cell value.
 *
 * `value` is the raw cell number (int for discrete grids, float for
 * continuous). `nStates` is the model's state count.
 *
 * - "state": golden-angle discrete colour by integer state; state 0 is dead /
 *   transparent. Non-integer / out-of-range values fall back to heatmap.
 * - "heatmap": viridis over the normalised value.
 * - "density": intensity ramp from transparent dead to the accent colour over
 *   the normalised value.
 */
export function stateColor(
  value: number,
  nStates: number,
  mode: PaletteMode = "state",
): RGBA {
  const intState = Number.isFinite(value) ? Math.trunc(value) : 0;
  const isDiscrete =
    Number.isInteger(value) && value >= 0 && value < Math.max(1, nStates);
  const norm = isDiscrete
    ? nStates > 1
      ? intState / (nStates - 1)
    : 0
    : clamp01(value);

  if (mode === "state") {
    if (!isDiscrete || intState === 0) return DEAD;
    const [r, g, b] = hslToRgb((intState * HUE_STEP) % 360, SATURATION, LIGHTNESS);
    return { r: toByte(r * 255), g: toByte(g * 255), b: toByte(b * 255), a: 255 };
  }

  const lr = VIRIDIS_LUT[Math.round(clamp01(norm) * (LUT_SIZE - 1)) * 3];
  const lg = VIRIDIS_LUT[Math.round(clamp01(norm) * (LUT_SIZE - 1)) * 3 + 1];
  const lb = VIRIDIS_LUT[Math.round(clamp01(norm) * (LUT_SIZE - 1)) * 3 + 2];

  if (mode === "heatmap") {
    return { r: lr, g: lg, b: lb, a: 255 };
  }

  // density: accent-hue intensity ramp
  const k = clamp01(norm);
  return {
    r: toByte(ACCENT.r * k),
    g: toByte(ACCENT.g * k),
    b: toByte(ACCENT.b * k),
    a: toByte(255 * k),
  };
}

/** Precompute the discrete palette for n states (state mode), includes dead. */
export function discretePalette(nStates: number): RGBA[] {
  const out: RGBA[] = [DEAD];
  for (let s = 1; s < nStates; s++) {
    out.push(stateColor(s, nStates, "state"));
  }
  return out;
}
