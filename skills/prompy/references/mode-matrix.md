# Prompy — Use-Case Matrix

Loaded on demand during Phase 1 (use-case detection) and Phase 3 (context gathering) — both by the SessionStart hook and the deep-dive skill.

The 5 use-cases describe **what kind of prompt this is**, not **how loud Prompy is**. Operating modes (co-pilot / auto-pilot / off) control loudness; use-cases control content strategy.

---

## The 5 Use-Cases

| Use-case | Trigger keywords | Primary enrichment target |
|---|---|---|
| **coding** | code, function, implement, bug, fix, refactor, test, repo, API, file, component, deploy, database, query, script, build, compile | Specificity + Actionability |
| **writing** | write, draft, document, blog, email, essay, copy, post, article, explain, describe, summarize, report, message | Context + Clarity |
| **creative** | story, design, brainstorm, generate, imagine, style, concept, idea, create, invent, name, brand, visualize | Mode-fit + Context |
| **strategy** | plan, analyze, compare, decide, research, advise, strategy, evaluate, recommend, prioritize, assess, choose | Actionability + Context |
| **other** | everything else — fallback | Even weights |

**Ambiguous use-case rule:** If coding + writing signals are both present (e.g., "write documentation for this function"), classify as **coding** — the code is the primary artifact. If truly ambiguous between two non-coding cases, pick **other** and ask the user to confirm.

**Use-case announcement (deep-dive only):** Tell the user the detected use-case before proceeding. In the inline hook flow, do not announce the use-case — the trace is one line, no extra noise.

---

## Per-Use-Case Context Gathering

### CODING use-case

**Codebase check (run first):**
- Does a git repo exist in cwd? (`git rev-parse --git-dir 2>/dev/null`)
- Does a CLAUDE.md exist? (`test -f CLAUDE.md`)
- If neither: skip the Explore subagent, fall back to inline questions

**If codebase exists — Explore subagent mandate:**
```
Read CLAUDE.md if it exists.
Run Glob to find files related to [keyword from prompt] — look in src/, app/, lib/, components/ directories.
Run Grep to find existing patterns matching [main verb from prompt].
Return a digest (max 200 words):
  - Relevant files found: [list with paths]
  - Existing patterns to follow: [1-2 examples]
  - Tech stack signals: [language, framework, key dependencies]
  - Missing context the prompt assumes: [what the user forgot to mention]
Do NOT dump file contents. Return the digest only.
```

**If no codebase — inline questions (ask all at once, one block):**
1. What language / framework / stack are you working in?
2. What file or module should this change happen in?
3. What does "done" look like — what should work after this change?

**Key enrichment additions:**
- Tech stack (language + framework)
- File path or module name
- Expected behavior / success criteria
- Existing patterns to follow (from digest)
- Test strategy (if applicable)

**Anti-patterns to call out:**
- No file path on a file-specific request
- "Fix" with no description of what's broken
- "Improve" with no metric or baseline
- Suggestion form ("Can you...?") when action is needed

---

### WRITING use-case

**Project doc check (run first):**
- Does a CLAUDE.md, README, or `docs/` directory exist?
- If yes AND the prompt references "our voice", "the team's style", or matching project conventions: spawn a brief read-only subagent (see below)
- Otherwise: ask inline questions

**If project docs warrant a subagent — Writing subagent mandate:**
```
Read CLAUDE.md if it exists. Then read README and any STYLE.md, CONTRIBUTING.md, or docs/style.md files.
Return a digest (max 200 words):
  - Voice / tone signals: [what the existing writing sounds like]
  - Format conventions: [length, structure, headings, code-block style]
  - Audience signals: [who the existing writing addresses]
Do NOT quote large excerpts. Return the digest only.
```

**Default inline questions (ask all at once):**
1. Who is the audience? (be specific — "non-technical founders", not "general audience")
2. What format? (email, blog post, Slack message, doc, social post, etc.)
3. What's the goal? What should the reader do or feel after reading?

(Optionally) 4. What tone? (formal, casual, direct, warm, authoritative)

**Key enrichment additions:**
- Audience description (specific persona)
- Format + approximate length
- Purpose / desired reader action
- Tone signal
- Subject or topic constraints

**Anti-patterns to call out:**
- No audience → output will be generic
- No format → Claude doesn't know what structure to use
- "Make it better" with no direction
- "Professional" as the only tone guidance (not actionable)

---

### CREATIVE use-case

**Style-source check (run first):**
- Does the project contain prior creative artifacts (assets/, examples/, designs/) or a STYLE.md / brand guide?
- If yes AND the prompt references "match our style", "like our brand", or similar: spawn a brief read-only subagent
- Otherwise: ask inline questions

**If style sources warrant a subagent — Creative subagent mandate:**
```
Read any STYLE.md, BRAND.md, or design-system documents.
Glob assets/, examples/, designs/ for prior creative artifacts.
Return a digest (max 200 words):
  - Aesthetic / style signals: [visual or tonal direction in existing work]
  - Constraint patterns: [what the existing work avoids]
  - Reference examples: [1-2 actual artifact names with one-line descriptions]
Do NOT quote large excerpts or transcribe assets. Return the digest only.
```

**Default inline questions (ask all at once):**
1. What medium? (short story, brand name, visual concept, product name, tagline, etc.)
2. Any style references, constraints, or things to avoid?
3. Who is this for? (target audience or use context)

**Key enrichment additions:**
- Medium + length/format
- Style reference or aesthetic direction
- Constraints (what's off-limits)
- Target audience
- Tone/feeling goal

**Anti-patterns to call out:**
- "Be creative" with zero constraint → unconstrained prompts produce generic output
- Over-constrained creative prompt → kills creative space (flag this as Mode-fit: 2)
- No medium specified → Claude won't know if this is text, visual concept, name, etc.

---

### STRATEGY use-case

**Decision-context check (run first):**
- Does the project contain decision records (ADRs, decisions/, CHANGELOG, RFC, ROADMAP)?
- If yes AND the prompt is about a decision that follows or relates to prior decisions: spawn a brief read-only subagent
- Otherwise: ask inline questions

**If decision sources warrant a subagent — Strategy subagent mandate:**
```
Read CLAUDE.md if it exists.
Look for ADRs/, decisions/, RFC*, ROADMAP.md, CHANGELOG.md.
Return a digest (max 200 words):
  - Recent decisions: [what was decided and why]
  - Active constraints: [budget, team size, deadlines mentioned]
  - Open questions / unresolved trade-offs: [what's still in flux]
Do NOT dump file contents. Return the digest only.
```

**Default inline questions (ask all at once):**
1. What decision or outcome are you trying to reach?
2. What constraints apply? (time, budget, team size, tools, etc.)
3. What context should inform this? (current state, prior attempts, stakes)

**Key enrichment additions:**
- Decision frame (what are the options or what is being decided)
- Constraints (real-world limits)
- Success criteria (what does the right answer look like)
- Background context (current state, what's been tried)
- Output format (recommendation, analysis, comparison table, action plan)

**Anti-patterns to call out:**
- No decision criteria → advice will be generic
- "What should I do?" with no context → Claude will hallucinate your situation
- No output format → strategy output defaults to prose when a table might be better

---

### OTHER use-case

No subagent. Ask 2-3 targeted questions based on what's most missing from the Phase 3 analysis.

Pick the top 2 weakest dimensions from the score and ask directly about them. Maximum 3 questions.

---

## Subagent Digest Contract (all use-cases)

When any use-case spawns a subagent, it MUST return ONLY this structure, max 200 words total:

```
Relevant files found:
  - [path]: [one-line description]

Existing patterns / signals:
  - [pattern name or description + brief example]

Domain-specific signals:
  - [language / framework / brand voice / decision context — use-case-appropriate]

Missing context the prompt assumes:
  - [what the user didn't mention but the response will need]
```

**Hard limits:**
- 200-word max
- No raw file content dumps
- No speculation — only what was actually found
- If nothing relevant found: return "No relevant patterns found in [paths checked]"

---

## Use-Case Override (deep-dive only)

Inside the `/prompy:prompy` deep-dive, the user can override auto-detection per invocation:
- `/prompy:prompy --coding [prompt]`
- `/prompy:prompy --writing [prompt]`
- `/prompy:prompy --creative [prompt]`
- `/prompy:prompy --strategy [prompt]`

If overridden, skip use-case detection and use the specified use-case's context-gathering path directly.

The inline hook flow does not support override flags — the hook detects use-case automatically and rewrites accordingly.
