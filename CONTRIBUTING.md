# Contributing to Prompy

Thanks for your interest in improving Prompy.

## What's worth contributing

- **New prompt patterns** in `skills/prompy/references/prompt-patterns.md` — real before/after examples with scores
- **Scoring rubric improvements** in `skills/prompy/references/scoring-rubric.md` — better dimension definitions, weights, or grade bands
- **Use-case matrix additions** in `skills/prompy/references/mode-matrix.md` — better keyword detection or per-use-case strategy
- **Behavioral context tuning** in `hooks/prompy-context.md` — sharpen the inline trace formats, intervention thresholds, or rationalization-rejection rules
- **Bug fixes** — incorrect scoring, broken hook behavior, malformed output, edge cases in the mode toggle

## Adding prompt patterns

Each new entry in `skills/prompy/references/prompt-patterns.md` must include:

1. A real before/after prompt pair with actual scores (not invented examples)
2. Every enrichment addition mapped to a specific principle in `skills/prompy/references/claude-prompting-principles.md`
3. A "what this teaches you" sentence — one transferable principle, concrete not generic

Example of a good "what this teaches you":
> "Always name the file and the expected behavior when asking Claude to fix a bug — it prevents Claude from guessing which bug and where."

Example of a bad one:
> "Be more specific in your prompts."

## Hook changes

`hooks/prompy-context.sh` and `hooks/prompy-context.md` are read at SessionStart, only.

- The `.sh` script must stay zero-LLM-token and exit 0 quickly. No network calls, no heavy I/O.
- The `.md` template is the behavioral spec Claude reads. Changes here directly change how Prompy acts in every session.

If you change the behavioral spec, test by:

1. Symlinking your dev clone as the install (see README "For contributors")
2. Restarting Claude Code
3. Trying a vague prompt like `fix the bug` (should trigger co-pilot or auto-pilot)
4. Trying a strong prompt with a file path + expected behavior (should silently passthrough)
5. Trying `* something vague` (should bypass)

## Pull request checklist

- [ ] Changes are scoped — one concern per PR
- [ ] New prompt patterns follow the three-part format above
- [ ] Hook changes preserve the zero-LLM-token rule for the bash script
- [ ] No new runtime dependencies introduced (python3 and bash only)
- [ ] README updated if user-facing behavior changes

## Testing changes locally

See the "For contributors" section of `README.md` for the local install path:

```
/plugin marketplace add ~/Dev/prompy
/plugin install prompy@prompy
/reload-plugins
```

For hook changes specifically, you need a full Claude Code quit + relaunch (Cmd+Q), not just `/reload-plugins`. Hooks register at session start.

## Issues

Open an issue before starting a large change. Small fixes and new prompt patterns can go straight to a PR.
