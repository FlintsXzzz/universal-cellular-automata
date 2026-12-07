#!/usr/bin/env bash
# Full verification gate. Every claim in DELIVERY_REPORT.md maps to a line here.
# Usage: scripts/verify.sh [--fast]
set -uo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PY="$ROOT/python/.venv/bin/python"
FAST=0
[[ "${1:-}" == "--fast" ]] && FAST=1

pass=0
fail=0
declare -a failures=()

run() {
  local name="$1"; shift
  printf '\n=== %s ===\n' "$name"
  if "$@"; then
    printf '  ✓ %s\n' "$name"
    pass=$((pass + 1))
  else
    printf '  ✗ %s\n' "$name"
    fail=$((fail + 1))
    failures+=("$name")
  fi
}

# --- environment -----------------------------------------------------------
printf 'host: %s\n' "$(uname -srm)"
printf 'node: %s\n' "$(node --version 2>/dev/null || echo missing)"
printf 'python: %s\n' "$("$PY" --version 2>/dev/null || echo missing)"

# --- python ----------------------------------------------------------------
run "python: full test suite" bash -c "cd '$ROOT/python' && '$PY' -m pytest -q"

run "python: every library model validates" bash -c "
  cd '$ROOT/python' && for f in '../shared/models/'*.json; do
    '$PY' -m uca_engine.cli validate \"\$f\" >/dev/null || exit 1
  done && echo '  all models valid'"

run "python: every pattern file parses and matches metadata" bash -c "
  cd '$ROOT/python' && '$PY' - <<'EOF'
import json, pathlib, sys
bad = 0
for p in sorted(pathlib.Path('../shared/patterns').glob('*.json')):
    d = json.loads(p.read_text())
    cells = d['cells']
    w = max(c[0] for c in cells) + 1
    h = max(c[1] for c in cells) + 1
    ok = len(cells) == len({tuple(c) for c in cells}) and w == d['width'] and h == d['height']
    print(f'  {p.stem:20s} {len(cells):3d} cells {w}x{h} {\"ok\" if ok else \"MISMATCH\"}')
    bad += 0 if ok else 1
sys.exit(1 if bad else 0)
EOF"

# --- fixtures --------------------------------------------------------------
if [[ $FAST -eq 0 ]]; then
  run "fixtures: regenerate deterministically" bash -c "
    cd '$ROOT' && before=\$(find shared/fixtures -name '*.json' -exec md5sum {} + | sort | md5sum)
    '$PY' scripts/gen_fixtures.py >/dev/null || exit 1
    after=\$(find shared/fixtures -name '*.json' -exec md5sum {} + | sort | md5sum)
    [[ \"\$before\" == \"\$after\" ]] || { echo '  fixtures not reproducible'; exit 1; }
    echo '  byte-identical after regeneration'"
fi

run "parity: fixtures reproducible" bash -c "
  cd '$ROOT' && '$PY' scripts/gen_parity_fixtures.py --check"

# --- web -------------------------------------------------------------------
if [[ -d "$ROOT/web/node_modules" ]]; then
  run "web: typecheck" bash -c "cd '$ROOT/web' && npx tsc --noEmit"
  run "web: unit + fixture tests" bash -c "cd '$ROOT/web' && npx vitest run"
  run "parity: three-way python/typescript/reference" bash -c "
    cd '$ROOT' && '$PY' scripts/parity_check.py shared/parity/cases.json"
  run "parity: evidence matrix up to date" bash -c "
    cd '$ROOT' && '$PY' scripts/gen_parity_matrix.py --check"
  run "web: production build" bash -c "cd '$ROOT/web' && npm run build"
else
  printf '\n! web/node_modules missing — run (cd web && npm install)\n'
  failures+=("web: dependencies not installed")
  fail=$((fail + 1))
fi

# --- summary ---------------------------------------------------------------
printf '\n==========================================\n'
printf 'passed: %d   failed: %d\n' "$pass" "$fail"
if [[ $fail -gt 0 ]]; then
  printf 'failures:\n'
  printf '  - %s\n' "${failures[@]}"
  exit 1
fi
printf 'all gates green\n'
