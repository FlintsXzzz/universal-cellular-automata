# Experiments

This guide covers the parameter-sweep runner `run_experiment` (Python only; the web
studio has no experiment UI). Source: `python/uca_engine/experiments/runner.py`,
`parameters.py`, `export.py`.

## Config format

A JSON object with these fields:

| Field | Type | Default | Notes |
| --- | --- | --- | --- |
| `model` | string | none | required; library model id |
| `shape` | array or string | model `defaultSize` | e.g. `[8, 8]` or `"8x8"` |
| `seeds` | array of int | `[0]` | one run per seed per parameter combo |
| `generations` | int | 1 | steps per run |
| `parameters` | object | `{}` | `{dotted.path: [values]}`; Cartesian product across keys |
| `record_every` | int | 1 | record a sample every N steps (1 = every step) |

Example config (`sweep.json`):

```json
{
  "model": "forest_fire",
  "shape": [8, 8],
  "seeds": [1, 2],
  "generations": 3,
  "parameters": { "rule.growth": [0.002, 0.005] },
  "record_every": 1
}
```

## Dotted-path parameter overrides

`parameters` maps a dotted path to a list of values. Each path is applied to a deep
copy of the model with `set_parameter` (`python/uca_engine/experiments/parameters.py`).
Supported paths follow nested dict keys, e.g.

- `rule.growth` → `model["rule"]["growth"]`
- `rule.parameters.wind` → `model["rule"]["parameters"]["wind"]`
- `parameters.seed` → `model["parameters"]["seed"]`

An unknown segment raises `SpecError("bad_parameter_path", "parameter path '...' not found", ...)`.

The Cartesian product of all value lists is run: 2 growth values × 2 seeds = 4 runs
in the example above.

## Running

CLI:

```bash
cat > /tmp/opencode/scratchpad/sweep.json <<'EOF'
{
  "model": "forest_fire",
  "shape": [8, 8],
  "seeds": [1, 2],
  "generations": 3,
  "parameters": { "rule.growth": [0.002, 0.005] },
  "record_every": 1
}
EOF
cd python
.venv/bin/python -m uca_engine.cli experiment /tmp/opencode/scratchpad/sweep.json --out /tmp/opencode/scratchpad/out
```

Expected: creates `/tmp/scratchpad/out/result.csv` and `/tmp/scratchpad/out/result.json`,
prints nothing on success, exit 0. Or from Python:

```python
from uca_engine.experiments.runner import run_experiment
from uca_engine.experiments.export import to_csv, to_json
result = run_experiment(config)
to_csv(result, "result.csv")
to_json(result, "result.json")
```

## CSV column layout (`to_csv`)

Long format: one row per (run, generation). Columns:

```
run, seed, generation, population, density, entropy, <param columns...>
```

Parameter column names are the dotted path with `.` and `-` replaced by `_`
(`rule.growth` → `rule_growth`). Verified output for the example:

```
run,seed,generation,population,density,entropy,rule_growth
1,1,1,38,0.59375,0.9744894033980523,0.002
1,1,2,38,0.59375,0.9744894033980523,0.002
1,1,3,38,0.59375,0.9744894033980523,0.002
2,2,1,35,0.546875,0.9936507116910404,0.002
2,2,2,35,0.546875,0.9936507116910404,0.002
2,2,3,36,0.5625,0.9886994082884974,0.002
3,1,1,38,0.59375,0.9744894033980523,0.005
3,1,2,39,0.609375,0.9652016987500656,0.005
3,1,3,39,0.609375,0.9652016987500656,0.005
4,2,1,35,0.546875,0.9936507116910404,0.005
4,2,2,35,0.546875,0.9936507116910404,0.005
4,2,3,36,0.5625,0.9886994082884974,0.005
```

## Reading the summary statistics

`result["summary"]` (and `result.json`'s `summary`) contains, computed over every
sampled generation across all runs:

| Key | Meaning |
| --- | --- |
| `mean_population` | mean of sampled `population` |
| `stdev_population` | sample standard deviation (n-1); 0 if fewer than 2 samples |
| `mean_density` | mean of sampled `density` |
| `stdev_density` | sample standard deviation |
| `mean_entropy` | mean of sampled `entropy` |
| `stdev_entropy` | sample standard deviation |

Verified summary for the example above:

```json
{
  "mean_population": 36.833333333333336,
  "stdev_population": 1.6422453217986943,
  "mean_density": 0.5755208333333334,
  "stdev_density": 0.0256600831531046,
  "mean_entropy": 0.9816968895361248,
  "stdev_entropy": 0.011368297458119202
}
```

`result["runs"]` is a list of `{seed, parameters, series}` where `series` entries
have `generation`, `population`, `density`, `stateCounts`, `entropy`.

## See also

- `docs/guides/python-api.md`
- `docs/guides/model-authoring.md`
- `docs/guides/troubleshooting.md` (`bad_parameter_path`)