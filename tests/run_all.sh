#!/usr/bin/env bash
# Run every Prompy test suite.
# Exits non-zero if any suite fails.
set -e

REPO_ROOT="$(cd "$(dirname "$0")/.." && pwd)"

echo "═══════════════════════════════════════════════════════"
echo "  Prompy test suite"
echo "═══════════════════════════════════════════════════════"

cd "$REPO_ROOT"

# Determine python interpreter (same fallback the hook uses)
if command -v python3 >/dev/null 2>&1; then
  PY=python3
elif command -v python >/dev/null 2>&1; then
  PY=python
else
  echo "FATAL: no python interpreter found"
  exit 1
fi

FAILURES=0

echo ""
echo "─── tests/test_hook.py ───"
if ! "$PY" tests/test_hook.py; then
  FAILURES=$((FAILURES + 1))
fi

echo ""
echo "─── tests/test_schema.py ───"
if ! "$PY" tests/test_schema.py; then
  FAILURES=$((FAILURES + 1))
fi

echo ""
echo "═══════════════════════════════════════════════════════"
if [ "$FAILURES" -eq 0 ]; then
  echo "  ALL SUITES PASSED"
  echo "═══════════════════════════════════════════════════════"
  exit 0
else
  echo "  $FAILURES SUITE(S) FAILED"
  echo "═══════════════════════════════════════════════════════"
  exit 1
fi
