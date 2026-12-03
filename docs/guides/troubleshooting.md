# Troubleshooting

Real failure modes observed in this repo, with the exact text the engine prints and
how to fix them. Python CLI errors are printed as `error[<code>]: <message>` and
exit 1 (see `python/uca_engine/cli.py`). Web engine errors are thrown as `SpecError`
with the same `code`/`message`/`path`.

## Failure-mode table

| Symptom / error text | Cause | Fix |
| --- | --- | --- |
| `error[bad_json]: <file>: <msg> at line <n>` | The model or experiment config file is not valid JSON. | Fix the JSON syntax (trailing commas, unquoted keys). Validate with `python -m json.tool`. |
| `error[unknown_model]: model 'X' not in library` | `uca run`/`experiment`/`Simulation` got an id that is not in `shared/models/` (or the library dir). | Run `uca list` to see valid ids; check spelling; or load the file with `load_model_file` / pass a dict. |
| `error[missing_shape]: no shape given and model has no defaultSize` | `Simulation` constructed without `shape=` and the model has no `defaultSize`. | Pass `shape=(h, w)` (Python) / `{ shape: [h, w] }` (web), or add a `defaultSize` block to the model. |
| `error[too_large]: N cells exceeds limit 16777216` | Grid cell count exceeds 2^24. | Reduce the shape; grids are dense typed arrays. |
| `error[unknown_rule_type]: unknown rule type 'X'` | `rule.type` is not one of the 13 supported types. | Use a supported type: `life`, `generations`, `elementary`, `totalistic`, `cyclic`, `majority`, `immigration`, `stochastic_fire`, `excitable`, `epidemic`, `vegetation`, `continuous`, `expression`. |
| `error[unknown_boundary]` / `error[unknown_update]` | `boundary` or `update` is outside its enum (common typo: `toroidal` instead of `periodic`). | Use one of `periodic`, `dead`, `reflective`, `clamp`; and `synchronous`, `sequential`, `random`. |
| `error[bad_parameter_path]: parameter path 'X' not found` | An experiment override dotted path does not exist in the model. | Check the path against the model JSON (`rule.growth`, not `growth`); see `experiments.md`. |
| `no_history: no previous generation available (at history)` | `step_back()` called before any `step()`, or after the history buffer was cleared. | Call `step()` first; raise `history_limit` if you need deeper undo. |
| Continuous-model mismatch beyond 1e-6 | Float accumulation order differs between NumPy (float64, cast at end) and JS. | This is expected. Assert `max|Δ| <= 1e-6`, never bit-exact equality, for `continuous` models. |
| Different results between `sequential`/`random` and `synchronous` | Those update modes break simultaneity by design. | Compare only within the same update mode; do not compare against literature values computed synchronously. |
| Node/Python version mismatch | The project is verified on Node 24.x and Python 3.14. Older/newer versions may fail to install or typecheck. | Use Node v24.21.0 and Python 3.14.4 (see `docs/TECH_STACK.md`). |
| `tsc` errors after editing model JSON | `web/src/models/*.json` are copies of `shared/models/*.json`; editing one side drifts the types/imported JSON. | Copy `shared/models/*.json` and `shared/patterns/*.json` into `web/src/...`, then run `npm run typecheck`. |
| Fixtures failing after editing `shared/models/*.json` | `tests/library-sync.test.ts` compares `shared/` to `web/src/`; `tests/fixtures.test.ts` replays fixtures. Web copies are stale. | Run `cp shared/models/*.json web/src/models/` and `cp shared/patterns/*.json web/src/patterns/`, then `npm test`. If you changed model semantics, regenerate fixtures with `python scripts/gen_fixtures.py`. |

## Additional notes

- The `asynchronous_random_subset` update mode is reserved but not implemented; both
  engines reject it with the `unknown_update` error code. Do not use it.
- `r()` in expressions consumes one PRNG draw per cell in row-major order. Changing
  draw order changes results and breaks cross-platform agreement.
- 3D grids are supported by both engines; the web layer does not render them (and
  currently renders nothing at all — see `web-studio.md`).

## See also

- `docs/guides/installation.md`
- `docs/guides/web-studio.md`
- `docs/guides/experiments.md`
- `docs/ARCHITECTURE.md` (error model, designed-but-not-shipped)