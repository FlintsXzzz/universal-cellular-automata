/**
 * Model library: the 20 models grouped by category, with name + description.
 * Selecting loads the model at its default size.
 *
 * The validated ModelSpec drops `category`/`description`, so we read them
 * straight from the shared model JSON files.
 */

import { useCallback } from "react";
import { loadLibrary } from "../simulation/spec";
import type { ModelSpec } from "../simulation/types";

import gameOfLifeJson from "../models/game_of_life.json";
import highlifeJson from "../models/highlife.json";
import seedsJson from "../models/seeds.json";
import dayAndNightJson from "../models/day_and_night.json";
import briansBrainJson from "../models/brians_brain.json";
import starWarsJson from "../models/star_wars.json";
import immigrationJson from "../models/immigration.json";
import rule30Json from "../models/rule30.json";
import rule90Json from "../models/rule90.json";
import rule110Json from "../models/rule110.json";
import rule184Json from "../models/rule184.json";
import cyclicJson from "../models/cyclic.json";
import forestFireJson from "../models/forest_fire.json";
import majorityJson from "../models/majority.json";
import excitableMediaJson from "../models/excitable_media.json";
import totalisticDemoJson from "../models/totalistic_demo.json";
import epidemicSirJson from "../models/epidemic_sir.json";
import rockPaperScissorsJson from "../models/rock_paper_scissors.json";
import vegetationJson from "../models/vegetation.json";
import leniaJson from "../models/lenia.json";

const META: Record<string, { category: string; description: string }> = {
  game_of_life: { category: gameOfLifeJson.category, description: gameOfLifeJson.description },
  highlife: { category: highlifeJson.category, description: highlifeJson.description },
  seeds: { category: seedsJson.category, description: seedsJson.description },
  day_and_night: { category: dayAndNightJson.category, description: dayAndNightJson.description },
  brians_brain: { category: briansBrainJson.category, description: briansBrainJson.description },
  star_wars: { category: starWarsJson.category, description: starWarsJson.description },
  immigration: { category: immigrationJson.category, description: immigrationJson.description },
  rule30: { category: rule30Json.category, description: rule30Json.description },
  rule90: { category: rule90Json.category, description: rule90Json.description },
  rule110: { category: rule110Json.category, description: rule110Json.description },
  rule184: { category: rule184Json.category, description: rule184Json.description },
  cyclic: { category: cyclicJson.category, description: cyclicJson.description },
  forest_fire: { category: forestFireJson.category, description: forestFireJson.description },
  majority: { category: majorityJson.category, description: majorityJson.description },
  excitable_media: { category: excitableMediaJson.category, description: excitableMediaJson.description },
  totalistic_demo: { category: totalisticDemoJson.category, description: totalisticDemoJson.description },
  epidemic_sir: { category: epidemicSirJson.category, description: epidemicSirJson.description },
  rock_paper_scissors: { category: rockPaperScissorsJson.category, description: rockPaperScissorsJson.description },
  vegetation: { category: vegetationJson.category, description: vegetationJson.description },
  lenia: { category: leniaJson.category, description: leniaJson.description },
};

const CATEGORY_ORDER = [
  "classical",
  "elementary",
  "complex",
  "scientific",
  "continuous",
  "custom",
];

function categoryLabel(cat: string): string {
  const map: Record<string, string> = {
    classical: "Classical",
    elementary: "Elementary (1D)",
    complex: "Complex",
    scientific: "Scientific",
    continuous: "Continuous",
    custom: "Custom",
  };
  return map[cat] || cat;
}

interface ModelPickerProps {
  onLoad: (m: ModelSpec) => void;
  currentId: string;
}

export function ModelPicker({ onLoad, currentId }: ModelPickerProps) {
  const library = loadLibrary();
  type ModelWithMeta = ModelSpec & { category?: string; description?: string };
  const models: ModelWithMeta[] = Object.values(library) as ModelWithMeta[];

  const byCategory = new Map<string, ModelSpec[]>();
  for (const m of models) {
    const group = byCategory.get(m.category ?? "custom") ?? [];
    group.push(m);
    byCategory.set(m.category ?? "custom", group);
  }

  const load = useCallback(
    (m: ModelSpec) => {
      onLoad(m);
    },
    [onLoad],
  );

  return (
    <div className="panel">
      <div className="panel-header">
        <span className="panel-title">Models</span>
      </div>
      <div className="panel-body">
        {CATEGORY_ORDER.flatMap((cat) => {
          const group = byCategory.get(cat);
          if (!group) return [];
          group.sort((a, b) => a.name.localeCompare(b.name));
          return [
            <div key={cat} className="section">
              <div className="section-title">{categoryLabel(cat)}</div>
              <div className="model-list">
                {group.map((m) => {
                  const meta = META[m.id];
                  return (
                    <button
                      key={m.id}
                      className={`model-item ${m.id === currentId ? "selected" : ""}`}
                      onClick={() => load(m)}
                      title={meta?.description ?? ""}
                    >
                      <span className="item-meta">
                        <span className="item-name">{m.name}</span>
                        <span className="item-desc">{meta?.description ?? ""}</span>
                      </span>
                    </button>
                  );
                })}
              </div>
            </div>,
          ];
        })}
      </div>
    </div>
  );
}
