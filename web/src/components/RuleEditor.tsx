/**
 * Rule editor: edits the current model's rule params. Every edit re-validates
 * through validateModel and renders the structured {code, message, path}
 * error inline instead of crashing. Changes are applied with "Apply model".
 */

import { useCallback, useState, useEffect } from "react";
import { validateModel } from "../simulation/spec";
import type { SpecError } from "../simulation/grid";
import type { ModelSpec } from "../simulation/types";
import type { SimulationControls } from "../hooks/useSimulation";

interface RuleEditorProps {
  controls: SimulationControls;
}

function cloneModel(m: ModelSpec): ModelSpec {
  return JSON.parse(JSON.stringify(m));
}

function parseList(s: string): number[] {
  return s
    .split(",")
    .map((x) => Number(x.trim()))
    .filter((n) => Number.isInteger(n) && Number.isFinite(n));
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

  useEffect(() => {
    if (sim) setDraft(cloneModel(sim.model));
  }, [sim]);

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

  const apply = useCallback(() => {
    if (!draft) return;
    if (!validate(draft)) return;
    controls.loadModel(draft);
  }, [controls, draft, validate]);

  if (!draft || !sim) return null;
  const rule = draft.rule as unknown as Record<string, unknown>;
  const rt = draft.rule.type;
  const num = (v: unknown) => String(asNum(v));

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

        {/* life / generations / immigration: B/S lists */}
        {(rt === "life" || rt === "generations" || rt === "immigration") && (
          <div className="section">
            <div className="section-title">Birth / survival</div>
            <div className="control-row" style={{ gap: 10 }}>
              <div className="field" style={{ width: 170 }}>
                <label>birth</label>
                <input
                  value={listString(rule.birth)}
                  onChange={(e) => setRuleField("birth", parseList(e.target.value))}
                />
              </div>
              <div className="field" style={{ width: 170 }}>
                <label>survival</label>
                <input
                  value={listString(rule.survival)}
                  onChange={(e) => setRuleField("survival", parseList(e.target.value))}
                />
              </div>
            </div>
          </div>
        )}

        {/* elementary: 8-bit table + code */}
        {rt === "elementary" && (
          <div className="section">
            <div className="section-title">Wolfram code (8-bit table)</div>
            <div className="control-row tight" style={{ gap: 6 }}>
              <div className="field" style={{ width: 120 }}>
                <label>code</label>
                <input
                  value={num(rule.code)}
                  onChange={(e) => {
                    const n = Math.max(0, Math.min(255, asNum(e.target.value)));
                    setRuleField("code", n);
                  }}
                />
              </div>
              <div className="rule-row">
                {[7, 6, 5, 4, 3, 2, 1, 0].map((i) => (
                  <div key={i} className="bit-toggle">
                    <input
                      type="checkbox"
                      checked = {Boolean(asNum(rule.code) & (1 << i))}
                      onChange={() => setRuleField("code", asNum(rule.code) ^ (1 << i))}
                    />
                    <span className="bit-label">{i}</span>
                  </div>
                ))}
              </div>
            </div>
            <div className="rule-note">
              Bit i = (left * 4 + center * 2 + right). Toggling a bit edits the
              code; editing the code retoggles the bits.
            </div>
          </div>
        )}

        {/* cyclic / excitable: threshold + states */}
        {(rt === "cyclic" || rt === "excitable") && (
          <div className="section">
            <div className="section-title">Threshold / states</div>
            <div className="control-row" style={{ gap: 10 }}>
              <div className="field" style={{ width: 140 }}>
                <label>threshold</label>
                <input
                  value={num(rule.threshold)}
                  onChange={(e) => setRuleField("threshold", asNum(e.target.value))}
                />
              </div>
              <div className="field" style={{ width: 140 }}>
                <label>states</label>
                <input
                  value={num(draft.states)}
                  onChange={(e) => setStates(asNum(e.target.value))}
                />
              </div>
            </div>
          </div>
        )}

        {/* continuous (Lenia): mu / sigma / dt */}
        {rt === "continuous" && (
          <div className="section">
            <div className="section-title">Lenia parameters</div>
            <div className="control-row" style={{ gap: 10 }}>
              {["mu", "sigma", "dt"].map((k) => (
                <div key={k} className="field" style={{ width: 130 }}>
                  <label>{k}</label>
                  <input
                    value={num(rule[k])}
                    onChange={(e) => setRuleField(k, asNum(e.target.value))}
                  />
                </div>
              ))}
            </div>
          </div>
        )}

        {/* epidemic_sir: beta / gamma */}
        {rt === "epidemic" && (
          <div className="section">
            <div className="section-title">SIR parameters</div>
            <div className="control-row" style={{ gap: 10 }}>
              <div className="field" style={{ width: 130 }}>
                <label>beta</label>
                <input
                  value={num(rule.beta)}
                  onChange={(e) => setRuleField("beta", asNum(e.target.value))}
                />
              </div>
              <div className="field" style={{ width: 130 }}>
                <label>gamma</label>
                <input
                  value={num(rule.gamma)}
                  onChange={(e) => setRuleField("gamma", asNum(e.target.value))}
                />
              </div>
            </div>
          </div>
        )}

        {/* vegetation: growth / mortality / spread */}
        {rt === "vegetation" && (
          <div className="section">
            <div className="section-title">Vegetation parameters</div>
            <div className="control-row" style={{ gap: 10 }}>
              {["growth", "mortality", "spread"].map((k) => (
                <div key={k} className="field" style={{ width: 130 }}>
                  <label>{k}</label>
                  <input
                    value={num(rule[k])}
                    onChange={(e) => setRuleField(k, asNum(e.target.value))}
                  />
                </div>
              ))}
            </div>
          </div>
        )}

        {/* stochastic_fire: growth / lightning */}
        {rt === "stochastic_fire" && (
          <div className="section">
            <div className="section-title">Forest fire parameters</div>
            <div className="control-row" style={{ gap: 10 }}>
              <div className="field" style={{ width: 130 }}>
                <label>growth</label>
                <input
                  value={num(rule.growth)}
                  onChange={(e) => setRuleField("growth", asNum(e.target.value))}
                />
              </div>
              <div className="field" style={{ width: 130 }}>
                <label>lightning</label>
                <input
                  value={num(rule.lightning)}
                  onChange={(e) => setRuleField("lightning", asNum(e.target.value))}
                />
              </div>
            </div>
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
                    <label>{k}</label>
                    <input
                      value={num(v)}
                      onChange={(e) => setParam(k, asNum(e.target.value))}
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

        <div className="control-row" style={{ marginTop: 10, gap: 8 }}>
          <button onClick={apply} disabled={!draft || Boolean(error)} className="accent">
            Apply model
          </button>
          <button
            onClick={() => {
              setDraft(cloneModel(sim.model));
              setError(null);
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
