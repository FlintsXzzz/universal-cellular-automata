/**
 * Rule editor: edits the current model's rule params. Every edit re-validates
 * through validateModel and renders the structured {code, message, path}
 * error inline instead of crashing. Changes are applied with "Apply model".
 *
 * Per-rule fields are data (`RULE_FIELDS`), not one JSX branch per rule type:
 * adding a rule family means adding a descriptor, not another block.
 */

import { useCallback, useState, useEffect } from "react";
import { validateModel } from "../simulation/spec";
import type { SpecError } from "../simulation/errors";
import type { ModelSpec } from "../simulation/types";
import type { SimulationControls } from "../hooks/useSimulation";

interface RuleEditorProps {
  controls: SimulationControls;
}

interface RuleFieldSpec {
  key: string;
  label: string;
  kind: "number" | "list";
  width?: number;
  target?: "rule" | "states" | "param";
  clamp?: [number, number];
}

const RULE_FIELDS: Record<string, RuleFieldSpec[]> = {
  life: [
    { key: "birth", label: "birth", kind: "list", width: 170 },
    { key: "survival", label: "survival", kind: "list", width: 170 },
  ],
  generations: [
    { key: "birth", label: "birth", kind: "list", width: 170 },
    { key: "survival", label: "survival", kind: "list", width: 170 },
  ],
  immigration: [
    { key: "birth", label: "birth", kind: "list", width: 170 },
    { key: "survival", label: "survival", kind: "list", width: 170 },
  ],
  elementary: [
    { key: "code", label: "code", kind: "number", width: 120, clamp: [0, 255] },
  ],
  cyclic: [
    { key: "threshold", label: "threshold", kind: "number", width: 140 },
    { key: "states", label: "states", kind: "number", width: 140, target: "states" },
  ],
  excitable: [
    { key: "threshold", label: "threshold", kind: "number", width: 140 },
    { key: "states", label: "states", kind: "number", width: 140, target: "states" },
  ],
  continuous: [
    { key: "mu", label: "mu", kind: "number" },
    { key: "sigma", label: "sigma", kind: "number" },
    { key: "dt", label: "dt", kind: "number" },
  ],
  epidemic: [
    { key: "beta", label: "beta", kind: "number" },
    { key: "gamma", label: "gamma", kind: "number" },
  ],
  vegetation: [
    { key: "growth", label: "growth", kind: "number" },
    { key: "mortality", label: "mortality", kind: "number" },
    { key: "spread", label: "spread", kind: "number" },
  ],
  stochastic_fire: [
    { key: "growth", label: "growth", kind: "number" },
    { key: "lightning", label: "lightning", kind: "number" },
  ],
};

const RULE_SECTION_TITLE: Record<string, string> = {
  life: "Birth / survival",
  generations: "Birth / survival",
  immigration: "Birth / survival",
  elementary: "Wolfram code (8-bit table)",
  cyclic: "Threshold / states",
  excitable: "Threshold / states",
  continuous: "Lenia parameters",
  epidemic: "SIR parameters",
  vegetation: "Vegetation parameters",
  stochastic_fire: "Forest fire parameters",
};

function cloneModel(m: ModelSpec): ModelSpec {
  return JSON.parse(JSON.stringify(m));
}

function parseList(s: string): number[] | null {
  const tokens = s
    .split(",")
    .map((x) => x.trim())
    .filter((x) => x.length > 0);
  const out: number[] = [];
  for (const token of tokens) {
    const n = Number(token);
    if (!Number.isInteger(n) || !Number.isFinite(n)) return null;
    out.push(n);
  }
  return Array.from(new Set(out)).sort((a, b) => a - b);
}

function listString(v: unknown): string {
  const arr = Array.isArray(v) ? v.slice() : [];
  return arr.sort((a, b) => (a as number) - (b as number)).join(",");
}

function asNum(v: unknown): number {
  return Number.isFinite(Number(v)) ? Number(v) : 0;
}

export function RuleEditor({ controls }: RuleEditorProps) {
  const sim = controls.sim;
  const [draft, setDraft] = useState<ModelSpec | null>(null);
  const [error, setError] = useState<{ code: string; message: string; path: string } | null>(null);
  const [parseError, setParseError] = useState<string | null>(null);
  const [rawLists, setRawLists] = useState<Record<string, string>>({});

  useEffect(() => {
    if (sim) {
      setDraft(cloneModel(sim.model));
      setParseError(null);
      setRawLists({});
    }
  }, [sim]);

  const updateNumber = useCallback(
    (key: string, text: string, apply: (n: number) => void) => {
      const n = Number(text);
      if (text.trim() === "" || !Number.isFinite(n)) {
        setParseError(`${key}: expected a number`);
        return;
      }
      setParseError(null);
      apply(n);
    },
    [],
  );

  const validate = useCallback((next: ModelSpec): boolean => {
    try {
      validateModel(next);
      setError(null);
      return true;
    } catch (e) {
      if (e instanceof Error && "asDict" in e) {
        const ed = e as unknown as SpecError;
        setError(ed.asDict());
      } else {
        setError({ code: "unknown", message: String(e), path: "" });
      }
      return false;
    }
  }, []);

  const setRuleField = useCallback((field: string, value: unknown) => {
    if (!draft) return;
    const next = cloneModel(draft);
    (next.rule as unknown as Record<string, unknown>)[field] = value;
    setDraft(next);
    validate(next);
  }, [draft, validate]);

  const setParam = useCallback((path: string, value: number) => {
    if (!draft) return;
    const next = cloneModel(draft);
    if (!next.parameters) next.parameters = {};
    (next.parameters as Record<string, number>)[path] = value;
    setDraft(next);
    validate(next);
  }, [draft, validate]);

  const setStates = useCallback((v: number) => {
    if (!draft) return;
    const next = cloneModel(draft);
    next.states = Math.max(2, v);
    setDraft(next);
    validate(next);
  }, [draft, validate]);

  const updateList = useCallback(
    (field: "birth" | "survival", text: string) => {
      setRawLists((prev) => ({ ...prev, [field]: text }));
      const values = parseList(text);
      if (values === null) {
        setParseError(`${field}: expected comma-separated integers`);
        return;
      }
      setParseError(null);
      setRuleField(field, values);
    },
    [setRuleField],
  );

  const apply = useCallback(() => {
    if (!draft) return;
    if (!validate(draft)) return;
    controls.loadModel(draft);
  }, [controls, draft, validate]);

  if (!draft || !sim) return null;
  const rule = draft.rule as unknown as Record<string, unknown>;
  const rt = draft.rule.type;
  const num = (v: unknown) => String(asNum(v));
  const fields = RULE_FIELDS[rt] ?? [];

  const fieldValue = (f: RuleFieldSpec): string => {
    if (f.kind === "list") return rawLists[f.key] ?? listString(rule[f.key]);
    if (f.target === "states") return num(draft.states);
    if (f.target === "param") return num(draft.parameters?.[f.key]);
    return num(rule[f.key]);
  };

  const onFieldChange = (f: RuleFieldSpec, text: string): void => {
    if (f.kind === "list") {
      updateList(f.key as "birth" | "survival", text);
      return;
    }
    updateNumber(f.key, text, (n) => {
      const value = f.clamp ? Math.max(f.clamp[0], Math.min(f.clamp[1], n)) : n;
      if (f.target === "states") setStates(value);
      else if (f.target === "param") setParam(f.key, value);
      else setRuleField(f.key, value);
    });
  };

  return (
    <div className="panel">
      <div className="panel-header">
        <span className="panel-title">Rule editor</span>
      </div>
      <div className="panel-body">
        <div className="section">
          <div className="section-title">Rule type</div>
          <div className="field" style={{ width: 160 }}>
            <label>type</label>
            <span className="badge mono">{rt}</span>
          </div>
          <div className="hint">States: {draft.states}&nbsp;·&nbsp;dtype: {draft.dtype}</div>
        </div>

        {fields.length > 0 && (
          <div className="section">
            <div className="section-title">{RULE_SECTION_TITLE[rt]}</div>
            <div className="control-row" style={{ gap: 10 }}>
              {fields.map((f) => (
                <div key={f.key} className="field" style={{ width: f.width ?? 130 }}>
                  <label htmlFor={`rule-${f.key}`}>{f.label}</label>
                  <input
                    id={`rule-${f.key}`}
                    value={fieldValue(f)}
                    onChange={(e) => onFieldChange(f, e.target.value)}
                  />
                </div>
              ))}
            </div>
            {rt === "elementary" && (
              <>
                <div className="rule-row">
                  {[7, 6, 5, 4, 3, 2, 1, 0].map((i) => (
                    <label key={i} className="bit-toggle">
                      <input
                        type="checkbox"
                        checked={Boolean(asNum(rule.code) & (1 << i))}
                        onChange={() => setRuleField("code", asNum(rule.code) ^ (1 << i))}
                      />
                      <span className="bit-label">{i}</span>
                    </label>
                  ))}
                </div>
                <div className="rule-note">
                  Bit i = (left * 4 + center * 2 + right). Toggling a bit edits the
                  code; editing the code retoggles the bits.
                </div>
              </>
            )}
          </div>
        )}

        {/* expression: free-form source */}
        {rt === "expression" && (
          <div className="section">
            <div className="section-title">Expression source</div>
            <textarea
              value={String(rule.source ?? "")}
              onChange={(e) => setRuleField("source", e.target.value)}
              rows={4}
              style={{ width: "100%", fontFamily: "inherit" }}
            />
            <div className="rule-note">
              Bindings: s n t x y z g r(). Re-validates on every keystroke.
            </div>
          </div>
        )}

        {/* generic parameters from the model */}
        {Object.keys(draft.parameters ?? {}).length > 0 && (
          <div className="section">
            <div className="section-title">Model parameters</div>
            <div className="control-row" style={{ flexDirection: "column", gap: 6 }}>
              {Object.entries(draft.parameters as Record<string, number>).map(
                ([k, v]) => (
                  <div key={k} className="field" style={{ width: 200 }}>
                    <label htmlFor={`param-${k}`}>{k}</label>
                    <input
                      id={`param-${k}`}
                      value={num(v)}
                      onChange={(e) =>
                        updateNumber(k, e.target.value, (n) => setParam(k, n))
                      }
                    />
                  </div>
                ),
              )}
            </div>
          </div>
        )}

        {error && (
          <div className="error-inline">
            <div>
              <span className="code">error[{error.code}]</span>{" "}
              {error.path ? ` (at ${error.path})` : ""}
            </div>
            <div style={{ marginTop: 3 }}>{error.message}</div>
          </div>
        )}

        {parseError && (
          <div className="error-inline" style={{ marginTop: 8 }}>
            <span className="code">error[input]</span> {parseError}
          </div>
        )}

        <div className="control-row" style={{ marginTop: 10, gap: 8 }}>
          <button
            onClick={apply}
            disabled={!draft || Boolean(error) || Boolean(parseError)}
            className="accent"
          >
            Apply model
          </button>
          <button
            onClick={() => {
              setDraft(cloneModel(sim.model));
              setError(null);
              setParseError(null);
              setRawLists({});
            }}
            className="ghost"
          >
            Revert
          </button>
        </div>
      </div>
    </div>
  );
}
