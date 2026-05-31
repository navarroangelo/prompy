# Prompy — Output Templates

Two families of templates:

1. **Inline traces** (one-line, used by the SessionStart hook for co-pilot and auto-pilot every-message grading)
2. **Deep-dive blocks** (fenced, used by the `/prompy:prompy` skill when the user explicitly wants a full report card)

The inline traces are NEVER mixed with the deep-dive blocks. Choose based on context.

---

# INLINE TRACES (Hook — co-pilot and auto-pilot)

These appear inside Claude's normal response flow. One line. No headers, no fences, no boxes.

## Co-pilot intervention (grade C/D/F)

```
✦ Prompy [co-pilot] — [Grade]: [weakest dimension] [score]/5 — [one-clause reason]. Improved: "[the rewritten prompt, max 200 chars]" — Run improved (y/enter), use original (n), or edit?
```

Then stop and wait for the user's reply.

**Examples:**

```
✦ Prompy [co-pilot] — C: Specificity 2/5 — no file or expected behavior named. Improved: "In src/auth/login.ts, fix the JWT expiry check so it throws AuthError when verification fails." — Run improved (y/enter), use original (n), or edit?
```

```
✦ Prompy [co-pilot] — D: Context 1/5 — no audience or format named. Improved: "Write a 150-word welcome email to first-time enterprise SaaS customers; tone: warm and direct; goal: re-confirm value." — Run improved (y/enter), use original (n), or edit?
```

## Co-pilot edit re-display

After the user types `edit [changes]`:

```
✦ Prompy — updated: "[the further-revised prompt]" — Run? (y/n)
```

## Auto-pilot annotation (grade C/D/F)

Prepend this single line to your normal response. Then continue with the response treating the improved prompt as the user's actual request.

```
✦ Prompy [auto-pilot] — rewrote "[original first 40 chars]…" → enriched ([what changed]). Type "use original" to revert.
```

**Examples:**

```
✦ Prompy [auto-pilot] — rewrote "fix the bug…" → enriched (added file: src/auth/login.ts, expected behavior). Type "use original" to revert.

[normal response continues here, addressing the improved prompt]
```

```
✦ Prompy [auto-pilot] — rewrote "write a welcome email…" → enriched (audience: enterprise SaaS, tone: warm/direct, length: 150 words). Type "use original" to revert.

[normal response continues here]
```

## Silent passthrough (grade A or B)

No trace. Respond normally to the user's original prompt. Do NOT mention Prompy.

## Bypass (prompt starts with `*`, slash command, conversational reply, etc.)

No trace. No grading. Respond normally.

---

# DEEP-DIVE BLOCKS (Skill — `/prompy:prompy`)

These appear ONLY inside the explicit `/prompy:prompy` deep-dive workflow. Never inside the hook's inline behavior.

## Analysis Block (Phase 2 of the deep-dive)

Shown immediately after use-case detection, before context gathering.

```
✦ Prompy [deep-dive] — analysis

Original: "[first 80 chars of prompt]…"
Use-case: [coding | writing | creative | strategy | other]

SCORE BREAKDOWN:
  Clarity       [score/5] — [one-sentence rationale]
  Specificity   [score/5] — [one-sentence rationale]
  Context       [score/5] — [one-sentence rationale]
  Actionability [score/5] — [one-sentence rationale]
  Mode-fit      [score/5] — [one-sentence rationale]

Overall: [Grade] ([numeric/100])

What's weakest:
  • [Dimension]: [one-line reason]
  • [Dimension]: [one-line reason]
  [• optional third]

Want me to explore context (codebase or project docs), or will you supply what's missing?
Type "explore" or reply with the missing info directly.
```

**Rules:**
- Each dimension rationale is one sentence, specific (name what's missing, not just the grade)
- "What's weakest" lists 2-3 lowest-scoring dimensions
- The branching question uses this exact wording

## Improved Prompt Block (Phase 5 of the deep-dive)

Shown after context is gathered. The improved prompt artifact + report card + approval choice.

```
✦ Prompy [deep-dive] — improved prompt ready.

---[ PROMPY: IMPROVED PROMPT ]---
[Improved prompt text — verbatim, ready to copy-paste or execute]
---[ END PROMPY PROMPT ]---

---[ PROMPY: REPORT CARD ]---
                  BEFORE    AFTER
  Clarity         [x/5]  →  [x/5]
  Specificity     [x/5]  →  [x/5]
  Context         [x/5]  →  [x/5]
  Actionability   [x/5]  →  [x/5]
  Mode-fit        [x/5]  →  [x/5]

  Overall:  [Grade] ([score]/100)  →  [Grade] ([score]/100)

What changed:
  1. [Specific change] — [why it matters per Claude prompting principles]
  2. [Specific change] — [why it matters per Claude prompting principles]
  3. [Specific change] — [why it matters per Claude prompting principles]

What this teaches you:
  "[One transferable principle the user can apply to future prompts — concrete, not generic]"
---[ END REPORT CARD ]---

Approve (enter or "yes") / Edit (type "edit [your changes]") / Use original (type "original")
```

**Rules:**
- "What changed" items: name the specific addition ("Added tech stack: React 18 + TypeScript"), not the category ("Added context")
- "What this teaches you": one sentence, transferable, concrete. Examples:
  - Good: "Always name the file and the expected behavior when asking Claude to fix a bug — it prevents Claude from guessing which bug and where."
  - Bad: "Be more specific in your prompts."
- The improved-prompt fencing is selectable for copy-paste; do not break it
- The three-choice footer is mandatory and uses this exact wording

## Already-Strong Output (deep-dive)

Use when the original prompt scores A (90+) in the deep-dive.

```
✦ Prompy [deep-dive] — prompt is strong ([Grade]: [score]/100). No enrichment needed.

Executing your original prompt.
```

No analysis block. No improved-prompt block. No report card. Just the confirmation and execution.

## No-Argument Invocation (deep-dive)

Use when the user types `/prompy:prompy` with no argument.

```
What prompt would you like me to deep-dive on?
```

Then proceed with the user's next message as the target prompt.

## Edit Handling (deep-dive)

When user types `"edit [their changes]"`:
1. Apply the changes to the improved prompt
2. Re-display the updated Improved Prompt Block (same fencing)
3. Ask for final approval: `"Updated. Approve (enter) or edit again?"`
4. Execute on approval

When user types `"original"`:
1. Acknowledge: `"Using your original prompt."`
2. Execute the original prompt verbatim
