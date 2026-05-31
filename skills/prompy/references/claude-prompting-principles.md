# Claude Prompting Principles
# Distilled from: https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices
# Used by Prompy as the ground truth for all prompt enrichment decisions.

---

## PRINCIPLE 1 — Be Clear and Direct

Claude responds well to explicit, specific instructions. Vague prompts produce vague output.

**Golden rule:** Show your prompt to a colleague with minimal context. If they'd be confused, Claude will be too.

Rules:
- Be specific about desired output format, length, and constraints
- Use numbered steps when order matters
- Explicitly request "above and beyond" behavior — don't imply it
- State scope explicitly: "Apply this to every section, not just the first"

**Weak:** `Create an analytics dashboard`
**Strong:** `Create an analytics dashboard. Include as many relevant features and interactions as possible. Go beyond the basics to create a fully-featured implementation.`

**Weak:** `Can you suggest some changes to improve this function?`
**Strong:** `Change this function to improve its performance.` (Claude will suggest, not implement, unless told explicitly)

---

## PRINCIPLE 2 — Add Context and Motivation

Explaining WHY an instruction matters helps Claude generalize correctly. Claude is smart enough to apply the reasoning, not just follow the rule.

Rules:
- Include the reason behind constraints or preferences
- Describe who will use the output and how
- Provide background on the system, workflow, or environment

**Weak:** `NEVER use ellipses`
**Strong:** `Your response will be read aloud by a text-to-speech engine, so never use ellipses since the text-to-speech engine will not know how to pronounce them.`

---

## PRINCIPLE 3 — Use Examples (Few-Shot Prompting)

Examples are one of the most reliable ways to steer output format, tone, and structure. 3–5 examples is optimal.

Rules:
- Make examples relevant — mirror your actual use case
- Make examples diverse — cover edge cases
- Wrap in `<example>` tags (multiple in `<examples>` tags)
- Use `<thinking>` tags inside examples to show reasoning patterns for complex tasks

---

## PRINCIPLE 4 — Structure with XML Tags

XML tags help Claude parse complex prompts unambiguously, especially when mixing instructions, context, examples, and variable inputs.

Common tags:
- `<instructions>` — what to do
- `<context>` — background information
- `<input>` — the variable content to process
- `<examples>` / `<example>` — few-shot examples
- `<document>` / `<document_content>` / `<source>` — for multi-document prompts
- `<thinking>` — reasoning section (for CoT or adaptive thinking examples)
- `<answer>` — final answer (separate from reasoning)

Rules:
- Use consistent, descriptive tag names
- Nest tags for natural hierarchies
- For long-context tasks: put long documents near the TOP of the prompt, query/instructions at the BOTTOM (improves response quality up to 30%)

---

## PRINCIPLE 5 — Give Claude a Role

Setting a role in the system prompt focuses behavior and tone. Even one sentence makes a difference.

**Example:** `You are a helpful coding assistant specializing in Python.`

Rules:
- Role should match the task domain
- More specific roles produce more targeted responses
- Combine role with explicit instructions for best results

---

## PRINCIPLE 6 — Control Output Format

Tell Claude what TO do, not what NOT to do.

Rules:
- Instead of: "Do not use markdown" → Use: "Your response should be composed of smoothly flowing prose paragraphs."
- Instead of: "Don't use bullet points" → Use: "Write in complete paragraphs. Only use lists when presenting truly discrete items."
- Use XML format indicators: "Write prose in `<smoothly_flowing_prose_paragraphs>` tags."
- Match your prompt style to your desired output style — Claude mirrors formatting cues

**For verbosity:** Add explicit length targets ("respond in 2-3 sentences" or "provide a comprehensive analysis")
**For conciseness:** `Provide concise, focused responses. Skip non-essential context, and keep examples minimal.`

---

## PRINCIPLE 7 — Be Explicit About Action vs. Suggestion

Claude interprets prompts literally. "Can you suggest...?" means suggest. "Change this..." means change it.

Rules:
- Use imperative form when you want action: "Fix", "Create", "Implement", "Write"
- Use question form only when you genuinely want suggestions
- For proactive action: add `<default_to_action>` guidance to system prompt
- For conservative action: add `<do_not_act_before_instructions>` guidance

---

## PRINCIPLE 8 — Define Success Criteria

For complex tasks, telling Claude what "done" looks like produces better output.

Rules:
- State the expected output format explicitly
- Define what a correct answer looks like
- For research: "Find X and verify across multiple sources"
- For code: describe expected behavior, not just the feature
- Ask Claude to self-check: "Before you finish, verify your answer against [criteria]"

---

## PRINCIPLE 9 — Provide Constraints Explicitly

Claude at lower effort levels is literal — it won't infer constraints you didn't state.

Rules:
- Name the target (file path, specific noun, proper noun, system name)
- Name the constraints (language, framework, style guide, word count, audience)
- Name what to avoid (don't hardcode, don't add abstractions beyond what's asked)
- Scope instructions explicitly: "apply to ALL files, not just the first"

---

## PRINCIPLE 10 — Avoid Over-Specification on Simple Tasks

Adding excessive instructions to simple prompts can cause overtriggering or overthinking.

Rules:
- Simple, scoped tasks don't need elaborate instructions
- More instructions ≠ better output; targeted instructions > volume of instructions
- Use "Use [tool] when it would enhance your understanding" not "ALWAYS use [tool]"
- Only add complexity when the task genuinely requires it

---

## THE 5 DIMENSIONS PROMPY GRADES AGAINST

Every prompt Prompy evaluates is scored on these five dimensions, each derived from the principles above:

### 1. Clarity (Principle 1)
Is the ask unambiguous? Would a colleague with minimal context understand exactly what's needed?
- **5** — Single, unambiguous request with clear deliverable
- **4** — Clear request, minor ambiguity in one aspect
- **3** — Request is understandable but requires inference
- **2** — Multiple interpretations possible; Claude will guess
- **1** — Vague or contradictory; output is unpredictable

### 2. Specificity (Principles 1, 9)
Are constraints, scope, target, and format named explicitly?
- **5** — Target named (file/system/person), constraints stated, format specified, scope defined
- **4** — Most specifics present; one key detail missing
- **3** — General request with some specifics; several gaps
- **2** — Minimal specifics; Claude must infer most details
- **1** — No specifics; open-ended with no anchors

### 3. Context (Principles 2, 5)
Does the prompt bring necessary background — the WHY, the environment, the audience?
- **5** — Role/persona stated, motivation explained, environment described, audience named
- **4** — Good context with one gap (e.g., motivation missing)
- **3** — Some context; Claude must assume significant background
- **2** — Minimal context; output will be generic
- **1** — No context; Claude is flying blind

### 4. Actionability (Principles 7, 8)
Can an agent act on this immediately without follow-up questions?
- **5** — Imperative form, success criteria defined, no ambiguous prerequisites
- **4** — Actionable with minor clarification needed
- **3** — Partially actionable; one blocker to execution
- **2** — Requires significant clarification before work can begin
- **1** — Cannot act; too vague, contradictory, or missing prerequisites

### 5. Mode-fit (Principles 3, 6)
Does the prompt use the right framing, format cues, and structure for its type (coding/writing/creative/strategy)?
- **5** — Format matches mode; examples provided if needed; structure appropriate
- **4** — Good fit with minor mismatch
- **3** — Acceptable but misses key mode-specific patterns
- **2** — Wrong framing for the task type
- **1** — Actively counterproductive framing

---

## ENRICHMENT DECISION GUIDE

When Prompy enriches a prompt, each addition must trace to one of these principles:

| What's missing | Add | Principle |
|---|---|---|
| No target named | File path, system name, specific noun | P1, P9 |
| No format specified | Output format, length, structure | P1, P6 |
| No WHY/motivation | Sentence explaining purpose or use | P2 |
| No audience/role | Who will read/use the output | P2, P5 |
| No success criteria | What "done" looks like | P8 |
| No constraints | Language, framework, scope limits | P9 |
| Suggestion when action needed | Rephrase to imperative form | P7 |
| No context for code | Tech stack, file structure, patterns | P2, P9 |
| Vague scope | Explicit scope statement | P1, P9 |
| No examples for complex task | 1-2 inline examples in `<example>` tags | P3 |

**Non-enrichment rule:** Never add fictional constraints, made-up file paths, or invented context. Only add what is reasonably derivable from the user's intent, gathered context, or mode-appropriate defaults.
