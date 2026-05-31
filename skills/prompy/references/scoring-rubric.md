# Prompy — Scoring Rubric
# Loaded on demand during Phase 3 (Analysis). Do not load into always-on context.

## The 5 Dimensions

Each dimension scores 1–5. See claude-prompting-principles.md for the underlying rationale.

---

### Dimension 1 — Clarity
**Question:** Is the ask unambiguous? Would a colleague with minimal context understand exactly what's needed?

| Score | Description | Example signal |
|---|---|---|
| 5 | Single, unambiguous request with clear deliverable | "Write a Python function that takes a list of dicts and returns the top 3 by 'score' key, descending" |
| 4 | Clear request, one minor ambiguity | "Fix the bug in the login flow" — clear, but which bug? |
| 3 | Understandable but requires inference about intent | "Make this better" — better how? |
| 2 | Multiple valid interpretations; Claude must guess | "Handle the error" — catch it? log it? retry? |
| 1 | Vague or contradictory; output is unpredictable | "Do the thing" / "Fix it" |

**Mode weighting:**
- All modes: 1× (base weight)
- Writing mode: 2× (clarity is especially high-stakes for written output)

---

### Dimension 2 — Specificity
**Question:** Are constraints, scope, target, and format named explicitly?

| Score | Description | Example signal |
|---|---|---|
| 5 | Target named, constraints stated, format specified, scope defined | "In src/auth/login.ts, fix the JWT expiry check to handle timezone offsets. Return only the changed function, no surrounding boilerplate." |
| 4 | Most specifics present; one key detail missing | Has file path + format, but no scope boundary |
| 3 | General request with some specifics; several gaps | "Fix the auth bug in login.ts" |
| 2 | Minimal specifics; Claude must infer most details | "Fix the auth bug" |
| 1 | No specifics; fully open-ended | "Fix the bug" |

**Mode weighting:**
- Coding mode: 2× (file paths, function names, and tech stack are critical)
- Strategy mode: 1× (specificity matters but is less binary)

---

### Dimension 3 — Context
**Question:** Does the prompt bring necessary background — the WHY, the environment, the audience?

| Score | Description | Example signal |
|---|---|---|
| 5 | Role/persona stated, motivation explained, environment described, audience named | "I'm building a SaaS onboarding flow. Write copy for the welcome email targeting non-technical founders. Goal: get them to complete setup in under 10 minutes." |
| 4 | Good context with one gap (motivation or audience missing) | Has environment + audience but no stated goal |
| 3 | Some context; Claude must assume significant background | "Write a welcome email for our app" |
| 2 | Minimal context; output will be generic | "Write a welcome email" |
| 1 | No context; Claude is flying blind | "Write an email" |

**Mode weighting:**
- Writing mode: 2× (audience and purpose are non-negotiable)
- Creative mode: 2× (medium, style, and constraints define the work)

---

### Dimension 4 — Actionability
**Question:** Can Claude act on this immediately without follow-up questions?

| Score | Description | Example signal |
|---|---|---|
| 5 | Imperative form, success criteria defined, no ambiguous prerequisites | "Refactor src/api/users.ts to use async/await instead of .then() chains. Tests must still pass." |
| 4 | Actionable with minor clarification needed | Has a clear action but one dependency is assumed |
| 3 | Partially actionable; one blocker to execution | "Update the user model" — needs to know which field |
| 2 | Requires significant clarification before work | "Can you help with my project?" |
| 1 | Cannot act; prerequisites unknown, contradictory, or missing | "Make it work" |

**Mode weighting:**
- Coding mode: 2× (ambiguous action = wrong code written)
- Strategy mode: 2× (ambiguous ask = useless advice)

---

### Dimension 5 — Mode-fit
**Question:** Does the prompt use the right framing, structure, and format cues for its type?

| Score | Description | Example signal |
|---|---|---|
| 5 | Format matches mode; examples provided if needed; structure appropriate | Coding: includes file refs + expected behavior. Writing: includes audience + format + tone. |
| 4 | Good fit with minor mismatch | Almost right structure but missing one mode-specific element |
| 3 | Acceptable but missing key mode patterns | Coding prompt phrased like a writing request ("describe how to fix...") |
| 2 | Wrong framing for the task type | Strategy task phrased as a single sentence with no decision criteria |
| 1 | Actively counterproductive framing | Asking for creative output with rigid prescriptive constraints that kill the work |

**Mode weighting:** 1× for all modes (mode-fit is already mode-specific by definition)

---

## Overall Grade Calculation

```
raw_score = (clarity × weight + specificity × weight + context × weight + actionability × weight + mode_fit × weight) / sum_of_weights
percentage = (raw_score / 5) × 100
```

Grade bands:
| Percentage | Grade | Meaning |
|---|---|---|
| 90–100 | A | Strong prompt — Prompy will not enrich |
| 75–89 | B | Good prompt — minor enrichment available |
| 60–74 | C | Adequate — meaningful enrichment possible |
| 45–59 | D | Weak — significant gaps; enrichment recommended |
| 0–44 | F | Very weak — enrichment strongly recommended |

**A-grade rule:** If the overall grade is A (90+), Prompy declares the prompt strong and stops. It does not enrich for the sake of enriching.

---

## Anti-patterns by Mode

### Coding anti-patterns (score these low on Specificity + Actionability)
- "Fix this" with no file path or description of broken behavior → Specificity: 1
- "Improve performance" with no target, no metric, no baseline → Specificity: 2
- "Can you look at my code?" → Actionability: 1 (suggestion, not action)
- "Refactor everything" → Specificity: 1, Actionability: 2

### Writing anti-patterns (score these low on Context + Clarity)
- No audience specified → Context: 2
- No format specified (email? blog post? Slack message?) → Clarity: 2
- "Make it better" → Clarity: 1
- "Write something professional" → Context: 1, Clarity: 2

### Creative anti-patterns (score low on Mode-fit + Context)
- "Be creative" with no medium, length, or constraint → Mode-fit: 1, Context: 1
- Over-specified creative prompt with rigid constraints → Mode-fit: 2
- No reference style or tone signal → Context: 2

### Strategy anti-patterns (score low on Actionability + Context)
- No decision criteria → Actionability: 2
- No context about constraints, resources, or stakes → Context: 1
- "What should I do?" with no background → Clarity: 1, Context: 1
- "Analyze this" with no output format → Mode-fit: 2

### Other anti-patterns (general)
- No success criteria for any complex task → Actionability: 2
- Generic ask with no domain signal → Context: 1
