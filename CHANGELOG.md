# Changelog

All notable changes to Prompy.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-06-01

Initial public release.

### Architecture

- **SessionStart hook** injects Prompy's behavioral context once per Claude Code session — zero token cost per prompt.
- **Two operating modes:**
  - `co-pilot` (default) — one-line nudge with the improved prompt; user approves with `y`, declines with `n`, or refines with `edit [changes]`
  - `auto-pilot` — silent rewrite, one-line annotation at the top of the response; user can revert with `use original`
  - `off` — disables hook intervention entirely; the deep-dive skill remains available
- **Mode persistence** — `~/.claude/prompy-mode` file, settable via `/prompy:mode [auto-pilot|co-pilot|off]`. Overridable per-shell via `PROMPY_MODE` env var.
- **Two skills:**
  - `/prompy:prompy [prompt]` — deep-dive workflow with fenced before/after report card and edit iteration
  - `/prompy:mode [auto-pilot|co-pilot|off]` — switches operating mode persistently

### Scoring

- 5 dimensions: Clarity, Specificity, Context, Actionability, Mode-fit. Each scored 1–5; weighted by use-case to produce a 0–100 grade.
- Intervention threshold: grade C or below (under 75). A/B grades pass through silently.
- A-grade short-circuit in the deep-dive: prompts scoring 90+ skip enrichment entirely.

### Use-case awareness

Prompy detects one of five use-cases and tailors enrichment + subagent strategy:

- **coding** — codebase Explore subagent (CLAUDE.md + Glob/Grep/Read for relevant files); inline questions as fallback
- **writing** — project doc subagent for tone (README, STYLE.md, docs/); inline audience/format/goal questions as fallback
- **creative** — brand/style guide subagent; inline medium/style/audience questions as fallback
- **strategy** — ADR/decisions subagent (ADRs, decisions/, ROADMAP); inline decision-criteria/constraints/stakes questions as fallback
- **other** — inline questions targeting the 2-3 weakest dimensions

### Bypass conditions

The hook tells Claude to skip grading entirely for:

- Prompts starting with `*` (explicit user bypass)
- Prompts starting with `#` (Claude Code memorize feature — these are memory directives)
- Slash commands (starting with `/`)
- Short replies (≤10 chars) during an active Prompy interaction
- Conversational messages ("thanks", "ok", etc.)

### Robustness

- `python3 || python` fallback for environments without `python3` on PATH (Windows compat)
- Hardened hook script: captures Python interpreter output and only emits when successful, never leaking partial JSON to Claude Code's hook reader
- Defense-in-depth on mode resolution: env var → file → default; unknown modes fall back to `co-pilot` instead of failing
- Hook script never blocks session start — always exits 0, even on error
- Quoted `${CLAUDE_PLUGIN_ROOT}` throughout (handles plugin paths with spaces)

### Tests

- `tests/test_hook.py` — 22 tests covering mode resolution, JSON output schema, template substitution, behavioral spec coverage, and performance (<500ms target)
- `tests/test_schema.py` — 26 tests covering manifest validity, version consistency, skill frontmatter, reference file integrity, license, and hook script structure
- `tests/run_all.sh` — runner that executes both suites

### Manual deep-dive (`/prompy:prompy`)

Six-phase workflow for users who want the full report card on demand:

1. Intake (read `$ARGUMENTS` or ask once)
2. Use-case detection (announce the detected use-case)
3. Score and explain (fenced analysis block with weakest dimensions)
4. Context gathering (subagent or inline questions per use-case strategy)
5. Enrichment (rewrite with traceability to Claude prompting principles)
6. Show and approve (fenced before/after report card with "what this teaches you")
7. Execute (run the approved prompt without Prompy framing)

### Reference content

Five reference files at `skills/prompy/references/`:

- `claude-prompting-principles.md` — 10 principles distilled from Claude's official prompt engineering docs
- `scoring-rubric.md` — 5-dimension 1-5 rubric with weights and grade bands
- `mode-matrix.md` — use-case detection keywords, per-use-case subagent mandates, and inline question fallbacks
- `output-templates.md` — exact formats for inline traces (hook) and deep-dive blocks (skill)
- `prompt-patterns.md` — 10 annotated before/after examples mapped to principles
