#!/bin/bash
# Clean rerun in a fresh package copy: "setup", then "run" through prt heavy (details in validate/compare_rerun.py).
set -euo pipefail

PKG="$(cd "$(dirname "$0")/.." && pwd)"
ROOT="$PKG/private/clean-rerun"
COPY="$ROOT/projects/study-010"
TOOLKIT_SRC="$(cd "$PKG/../../toolkit" && pwd)"
LOGS="$ROOT/logs"

setup() {
  if [ -e "$ROOT" ]; then
    echo "refusing to reuse $ROOT" >&2
    exit 1
  fi
  mkdir -p "$COPY/results" "$ROOT/toolkit/prt" "$ROOT/home" "$ROOT/tmp" "$LOGS"
  /usr/bin/python3 - "$PKG" "$COPY" <<'PY'
import json, os, shutil, sys
pkg, copy = sys.argv[1], sys.argv[2]
seal = json.load(open(os.path.join(pkg, "results", "freeze.json")))
for rel in list(seal["files"]) + ["results/freeze.json"]:
    os.makedirs(os.path.dirname(os.path.join(copy, rel)), exist_ok=True)
    shutil.copyfile(os.path.join(pkg, rel), os.path.join(copy, rel))
print(f"copied {len(seal['files'])} sealed files and results/freeze.json")
PY
  command cp -f "$TOOLKIT_SRC"/prt/*.py "$ROOT/toolkit/prt/"
  (cd "$COPY/environment" && UV_NO_CACHE=1 uv sync --frozen --no-cache --python 3.12) > "$LOGS/uv-sync.log" 2>&1
  PYTHONDONTWRITEBYTECODE=1 "$COPY/environment/.venv/bin/python" "$COPY/scripts/fetch_inputs.py" > "$LOGS/fetch-inputs.log" 2>&1
  (cd "$ROOT/toolkit" && /usr/bin/python3 -B -m prt check-seal "$COPY") > "$LOGS/check-seal.log" 2>&1
  command cat "$LOGS/fetch-inputs.log" "$LOGS/check-seal.log"
}

run() {
  local envs=(PATH=/usr/bin:/bin:/usr/sbin:/sbin "HOME=$ROOT/home" "TMPDIR=$ROOT/tmp/" "LANG=${LANG:-en_US.UTF-8}")
  (cd "$COPY" && /usr/bin/env -i "${envs[@]}" PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src \
      environment/.venv/bin/python -m pytest -q -p no:cacheprovider tests) > "$LOGS/tests.log" 2>&1 \
    && echo "tests: exit 0" || echo "tests: exit $?"
  local rc=0
  /usr/bin/env -i "${envs[@]}" "$COPY/environment/.venv/bin/python" "$COPY/scripts/run_extension.py" \
    > "$LOGS/run-console.log" 2>&1 || rc=$?
  echo "runner exit $rc"
  return $rc
}

case "${1:-}" in
  setup) setup ;;
  run) run ;;
  *) echo "usage: $0 setup|run" >&2; exit 2 ;;
esac
