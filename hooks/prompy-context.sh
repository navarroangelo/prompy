#!/usr/bin/env bash
# Prompy — SessionStart hook
# Injects Prompy's behavioral context into the Claude Code session.
# Reads mode from PROMPY_MODE env var, then ~/.claude/prompy-mode file, then defaults to co-pilot.
# If mode is "off", exits silently (no context injected).
# Always exits 0 — never blocks session start.

set -euo pipefail

# --- Resolve python interpreter (Windows compat: prefer python3, fall back to python) ---
if command -v python3 >/dev/null 2>&1; then
  PYTHON=python3
elif command -v python >/dev/null 2>&1; then
  PYTHON=python
else
  # Neither python3 nor python available — silent passthrough
  exit 0
fi

# --- Resolve mode (precedence: env > file > default) ---
# Use parameter expansion with defaults to tolerate unset HOME (e.g., in daemon contexts)
MODE="${PROMPY_MODE:-}"
MODE_FILE="${HOME:-}/.claude/prompy-mode"

if [ -z "$MODE" ] && [ -n "${HOME:-}" ] && [ -f "$MODE_FILE" ]; then
  MODE=$(tr -d '[:space:]' < "$MODE_FILE" 2>/dev/null || echo "")
fi

MODE="${MODE:-co-pilot}"

# Off = silent passthrough
if [ "$MODE" = "off" ]; then
  exit 0
fi

# Defense in depth: invalid mode falls back to co-pilot
case "$MODE" in
  co-pilot|auto-pilot) ;;
  *) MODE="co-pilot" ;;
esac

# --- Load behavioral template ---
TEMPLATE_FILE="${CLAUDE_PLUGIN_ROOT:-}/hooks/prompy-context.md"

if [ -z "${CLAUDE_PLUGIN_ROOT:-}" ] || [ ! -f "$TEMPLATE_FILE" ]; then
  # Plugin root unset or template missing — silent passthrough
  exit 0
fi

# --- Emit context JSON ---
# Capture python output so a partial python failure never leaks malformed JSON to stdout.
# `|| true` prevents `set -e` from killing the script on python failure.
OUTPUT=$("$PYTHON" - "$MODE" "$TEMPLATE_FILE" "${CLAUDE_PLUGIN_ROOT}" <<'PY' 2>/dev/null || true
import json, sys

try:
    mode = sys.argv[1]
    template_path = sys.argv[2]
    plugin_root = sys.argv[3]

    with open(template_path) as f:
        template = f.read()

    context = template.replace('{MODE}', mode).replace('{CLAUDE_PLUGIN_ROOT}', plugin_root)

    print(json.dumps({
        "hookSpecificOutput": {
            "hookEventName": "SessionStart",
            "additionalContext": context
        }
    }))
except Exception:
    # Any failure: emit nothing, let the bash wrapper exit silently
    sys.exit(1)
PY
)

# Only emit if python produced output (validated downstream by Claude Code's JSON parser)
if [ -n "$OUTPUT" ]; then
  echo "$OUTPUT"
fi

exit 0
