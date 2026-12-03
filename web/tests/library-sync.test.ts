/**
 * The web app loads its own copies of the model and pattern library so the
 * bundle does not reach outside `web/`. Those copies must stay identical to
 * `shared/`, otherwise the two engines evolve silently different models and the
 * cross-platform claim in docs/SEMANTICS.md becomes false.
 */

import { describe, expect, it } from "vitest";
import { readFileSync, readdirSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const webRoot = resolve(here, "..");
const sharedRoot = resolve(webRoot, "..", "shared");

function readJson(path: string): unknown {
  return JSON.parse(readFileSync(path, "utf8"));
}

function names(dir: string): string[] {
  return readdirSync(dir)
    .filter((f) => f.endsWith(".json"))
    .sort();
}

describe("web library copies match shared/", () => {
  it.each([
    ["models", "models"],
    ["patterns", "patterns"],
  ])("%s are in sync", (sharedDir, webDir) => {
    const sharedNames = names(join(sharedRoot, sharedDir));
    const webNames = names(join(webRoot, "src", webDir));

    expect(sharedNames.length).toBeGreaterThan(0);
    expect(webNames).toEqual(sharedNames);

    for (const name of sharedNames) {
      const a = readJson(join(sharedRoot, sharedDir, name));
      const b = readJson(join(webRoot, "src", webDir, name));
      expect(b, `${webDir}/${name} drifted from shared/${sharedDir}/${name}`).toEqual(a);
    }
  });
});
