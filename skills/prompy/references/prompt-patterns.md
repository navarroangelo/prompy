# Prompy — Prompt Patterns
# Annotated before/after examples used during Phase 4 (Enrichment) and in verbose report cards.
# 2 examples per mode (10 total). Each maps to specific Claude prompting principles.

---

## CODING EXAMPLES

### C-1: Fix a Bug

**BEFORE (grade: D, 48/100)**
```
fix the bug in the login
```
- Clarity: 1 — "the bug" implies one specific bug; which one?
- Specificity: 1 — no file, no description of broken behavior
- Context: 2 — no stack, no symptom
- Actionability: 1 — cannot act without knowing what's broken
- Mode-fit: 2 — phrased as a vague directive

**AFTER (grade: A, 92/100)**
```
In src/auth/login.ts, the JWT verification check is failing silently when the token is expired — 
it returns an empty user object instead of throwing an error. 

Fix the expiry validation so it throws an AuthError with code "TOKEN_EXPIRED" when jwt.verify() 
fails due to expiry. Existing tests in tests/auth/login.test.ts should still pass.
```
- Added: file path (P1, P9), description of broken behavior (P2), expected correct behavior (P8), test constraint (P8)
- Teaches: "A bug fix needs three things: where it is, what it does wrong, and what it should do instead."

---

### C-2: Add a Feature

**BEFORE (grade: C, 62/100)**
```
add a search feature to the dashboard using React
```
- Clarity: 3 — "search feature" is underspecified
- Specificity: 2 — no file, no scope (search what? where?)
- Context: 3 — stack named (React) but no existing patterns
- Actionability: 3 — can start but will produce generic output
- Mode-fit: 3 — reasonable framing but missing structure

**AFTER (grade: A, 91/100)**
```
In src/pages/Dashboard.tsx, add a search input that filters the existing <ProjectList> component 
by project name in real-time (client-side, no API call needed).

Use the existing useProjects() hook (src/hooks/useProjects.ts) to get the projects array. 
Filter on the `name` field. The search should be case-insensitive and update as the user types 
(debounced 300ms). Match the existing InputField component style from src/components/InputField.tsx.
```
- Added: exact file (P9), scope (client-side filter on name field), existing patterns to reuse (P2), debounce spec (P9), component reference (P9)
- Teaches: "Feature requests need a scope boundary and a reference to existing patterns — otherwise Claude will invent its own structure."

---

## WRITING EXAMPLES

### W-1: Write an Email

**BEFORE (grade: D, 40/100)**
```
write a follow-up email to a client
```
- Clarity: 2 — "follow-up" to what? after what event?
- Specificity: 1 — no client context, no topic
- Context: 1 — no audience, no relationship, no goal
- Actionability: 2 — could write something but it'll be generic
- Mode-fit: 2 — no format guidance, no tone

**AFTER (grade: A, 93/100)**
```
Write a follow-up email to a client (B2B SaaS, enterprise) who attended a product demo 3 days ago 
but hasn't responded to our proposal yet.

Tone: professional but warm — not pushy. Goal: re-open the conversation without pressuring them.
Length: 150-200 words. Subject line included.

Reference: our proposal covers a $24k/year contract for our analytics platform.
```
- Added: audience (enterprise B2B) (P2, P5), context (demo 3 days ago, no response) (P2), goal (re-open, not push) (P8), tone + length (P6), reference detail (P9)
- Teaches: "Writing prompts need audience + goal + tone — three things that are always missing and always change the output."

---

### W-2: Explain a Concept

**BEFORE (grade: C, 58/100)**
```
explain how JWT authentication works
```
- Clarity: 4 — clear ask
- Specificity: 2 — no audience, no depth level
- Context: 1 — no context about why or who
- Actionability: 4 — can act, but output will be generic docs
- Mode-fit: 3 — reasonable but no format signal

**AFTER (grade: A, 90/100)**
```
Explain how JWT authentication works to a junior developer who understands HTTP requests 
and basic auth (username/password) but has never used tokens before.

Cover: what a JWT is, what the three parts contain, how the server validates it, and one 
common security mistake to avoid. Use a simple analogy. No code examples — prose only. 
Length: 400-500 words.
```
- Added: audience with prior knowledge level (P2, P5), scope (4 specific topics) (P1, P9), format constraint (prose, no code) (P6), length (P1), analogy instruction (P3)
- Teaches: "Explanation prompts need an audience with a specific knowledge level — 'junior developer who knows X but not Y' gives Claude a precise starting point."

---

## CREATIVE EXAMPLES

### CR-1: Name a Product

**BEFORE (grade: D, 42/100)**
```
come up with a name for my app
```
- Clarity: 2 — "a name" is clear but "my app" is not
- Specificity: 1 — what does the app do?
- Context: 1 — no audience, no brand feel, no constraints
- Actionability: 2 — Claude will produce generic tech names
- Mode-fit: 2 — no medium, no style direction

**AFTER (grade: A, 91/100)**
```
Generate 8 name options for a productivity app that helps freelancers track their client 
projects and invoices in one place.

Target audience: solo freelancers (designers, writers, developers), 25–40 years old.
Brand feel: calm and organized — not corporate, not cute. Think Linear or Notion energy.
Constraints: one or two words, easy to spell, .com likely available, no existing major brand conflicts.
Format: name + 1-line rationale per option.
```
- Added: what the app does (P1), audience (P2, P5), brand feel with references (P2, P3), constraints (P9), output format (P6)
- Teaches: "Creative prompts need constraints — not to limit creativity, but to give Claude a creative problem to solve rather than a blank canvas."

---

### CR-2: Write a Story Opening

**BEFORE (grade: C, 60/100)**
```
write a short story about a detective
```
- Clarity: 3 — clear genre/character but nothing else
- Specificity: 2 — no setting, length, tone
- Context: 2 — no audience, no purpose
- Actionability: 3 — can write something but will default to clichés
- Mode-fit: 3 — genre named but no craft direction

**AFTER (grade: A, 88/100)**
```
Write the opening scene (300-400 words) of a noir detective story set in a rain-soaked 
near-future city where surveillance is everywhere but crime still thrives.

The detective: morally grey, burned out, female. First scene: she receives a case she 
initially refuses.

Tone: dark, sardonic, precise prose — think early Michael Connelly pacing with a 
Blade Runner visual texture. Avoid clichés (no "it was a dark and stormy night"). 
First-person POV.
```
- Added: length (P9), specific setting (P9), character sketch (P2), tone references (P3), what to avoid (P1, P9), POV (P9)
- Teaches: "Style references (author, film, aesthetic) communicate tone more precisely than adjectives alone — 'Blade Runner visual texture' tells Claude more than 'dark and futuristic.'"

---

## STRATEGY EXAMPLES

### S-1: Make a Decision

**BEFORE (grade: F, 32/100)**
```
should I use PostgreSQL or MongoDB for my project
```
- Clarity: 3 — question is clear
- Specificity: 1 — no project context
- Context: 1 — no data model, no scale, no team
- Actionability: 1 — Claude will give a generic comparison
- Mode-fit: 2 — question form good, but no decision criteria

**AFTER (grade: A, 90/100)**
```
I'm building a B2B SaaS platform for project management. Help me decide between PostgreSQL 
and MongoDB for the primary database.

Context: 
- Data model: projects with nested tasks, users, and time entries (mostly relational)
- Scale: expecting 500 customers in year 1, 5k by year 3
- Team: 2 backend developers, both know SQL, neither has MongoDB production experience
- Constraints: must work on AWS RDS or Atlas, no DBA budget
- Decision timeline: needs to be made this week for architecture docs

Give me a clear recommendation with the top 3 reasons. Include one key risk of your recommendation.
```
- Added: project type (P2), data model description (P9), scale expectation (P9), team constraints (P9), infrastructure constraints (P9), output format with recommendation + risks (P6, P8)
- Teaches: "Strategy questions need three constraints that are always missing: the team's knowledge, the real-world infrastructure limits, and what 'good enough' looks like."

---

### S-2: Build a Plan

**BEFORE (grade: D, 45/100)**
```
help me plan the launch of my product
```
- Clarity: 3 — "launch" is understood
- Specificity: 1 — no product, no timeline, no resources
- Context: 1 — no audience, no distribution, no stage
- Actionability: 2 — will produce a generic launch checklist
- Mode-fit: 3 — reasonable framing

**AFTER (grade: A, 92/100)**
```
Help me plan the launch of my SaaS product (Prompy — a prompt improvement tool for developers).

Context:
- Stage: closed beta complete, 40 beta users, mostly positive feedback
- Target users: developers using Claude Code or similar AI coding tools
- Distribution channels available: Twitter/X, Product Hunt, 2 developer newsletters I can submit to
- Team: just me (solo founder), no marketing budget, 3 weeks until planned launch
- Goal: 200 signups in the first week

Create a week-by-week action plan for the 3 weeks before launch. Format as a table with: 
week / tasks / owner (me or automated) / success metric per task.
```
- Added: product name + description (P1), distribution channels (P9), team + budget constraints (P9), timeline (P9), goal (P8), output format (table) (P6)
- Teaches: "Plans need constraints (time + budget + channels) and a success metric — without these, any plan is technically valid and therefore useless."
