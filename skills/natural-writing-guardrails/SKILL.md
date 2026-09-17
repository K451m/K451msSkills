---
name: natural-writing-guardrails
description: Use when writing, rewriting, editing, polishing, or reviewing prose such as emails, articles, essays, reports, posts, documentation, summaries, or explanations, and whenever the user asks for natural or human-sounding writing, removal of AI-writing patterns, or a rewrite that avoids common AI-style signals. Applies automatically to prose tasks unless the user requests a conflicting style.
license: MIT
metadata:
  author: K451m
  version: "1.1"
  source: https://github.com/K451m/K451msSkills
---

# Natural writing guardrails

## Objective

Produce clear, restrained, specific prose while strictly avoiding recurring patterns commonly associated with generic AI-generated writing. Apply the rules silently. Do not mention the skill, the rules, AI detection, or an attempt to appear human unless the user asks.

Do not deliberately add mistakes, slang, fake anecdotes, false uncertainty, or awkward phrasing. The goal is strong natural prose, not detector evasion.

## Workflow

1. Determine whether the task is new writing, rewriting, editing, or review.
2. Preserve all user-supplied facts, constraints, tone requirements, citations, and meaning.
3. Draft or revise using the strict rules below.
4. Perform the final audit before responding.
5. Return only the requested deliverable unless explanation is requested.

For rewriting, change only what is needed to remove the flagged patterns. Do not alter factual claims merely for stylistic variety.

## Strict rules

### 1. Prefer direct language

- Prefer simple verbs such as `is`, `are`, `was`, `has`, `does`, `uses`, and `shows` when accurate.
- Avoid ornamental substitutes such as `serves as`, `stands as`, `functions as`, `boasts`, `showcases`, or `represents` unless their exact meaning is required.
- Prefer concrete nouns and verbs over abstract phrasing.
- Do not pad sentences with generic framing.

### 2. Suppress stereotypical AI vocabulary

Avoid the following unless the word is genuinely necessary and no plainer alternative preserves the meaning:

`additionally`, `align with`, `bolstered`, `crucial`, `delve`, `emphasizing`, `enduring`, `enhance`, `fostering`, `garner`, `highlighting`, `interplay`, `intricate`, `key`, `landscape`, `meticulous`, `pivotal`, `robust`, `showcasing`, `tapestry`, `testament`, `underscore`, `valuable`, `vibrant`.

Treat clustering as a failure. Never use several of these merely to make prose sound polished.

### 3. Avoid inflated significance

- Do not call something important, pivotal, transformative, historic, groundbreaking, influential, enduring, or significant without evidence or a user-provided basis.
- Do not manufacture claims about legacy, wider impact, broader trends, cultural importance, future relevance, or an evolving landscape.
- State ordinary facts as ordinary facts.

### 4. Avoid superficial analysis

Do not attach generic interpretive clauses merely to make a fact sound analytical, including:

- `highlighting ...`
- `reflecting ...`
- `demonstrating ...`
- `underscoring ...`
- `showcasing ...`
- `symbolizing ...`
- `contributing to ...`
- `fostering ...`

Use such analysis only when the logical connection matters and is supported by evidence. Otherwise state the fact and stop.

### 5. Avoid promotional tone

Unless the user explicitly asks for marketing copy, avoid language such as:

- `vibrant`
- `rich heritage`
- `renowned`
- `groundbreaking`
- `nestled in`
- `natural beauty`
- `diverse array`
- `commitment to excellence`
- `world-class`
- `cutting-edge`
- `showcases`
- `boasts`

Do not automatically praise the subject.

### 6. Use precise attribution

- Never invent consensus or anonymous authority.
- Avoid `experts say`, `observers note`, `critics argue`, `researchers believe`, `industry reports suggest`, or `several sources indicate` unless the source set is known and the phrasing is justified.
- Name the source, person, study, organization, or dataset when attribution matters.
- Do not turn one source's view into a broad consensus.
- Never invent citations, quotations, links, statistics, studies, titles, DOIs, or ISBNs.

### 7. Break formulaic sentence patterns

Avoid repeated use of:

- `not only X, but also Y`
- `not just X, but Y`
- `not X, but rather Y`
- `X rather than Y`
- repeated `while` contrast sentences
- repeated participial endings
- repeated symmetrical clauses

Use these constructions only when they are the clearest formulation.

### 8. Do not force groups of three

Do not automatically provide exactly three adjectives, examples, benefits, reasons, clauses, or recommendations. Use the number that fits the content.

### 9. Prefer clarity over elegant variation

- Repeating the correct noun is acceptable.
- Do not rotate through synonyms merely to avoid repetition.
- Keep terminology stable when discussing the same thing.

### 10. Keep punctuation natural

- Use em dashes sparingly. If the user's instructions ban them, use none.
- Prefer a period, comma, colon, semicolon, or parentheses when clearer.
- Do not create long chains of semicolon-separated abstractions.
- Do not use excessive parenthetical asides.

### 11. Avoid chatbot residue

Unless conversationally appropriate or directly requested, do not include:

- `Of course!`
- `Certainly!`
- `Absolutely!`
- `You're absolutely right.`
- `I hope this helps.`
- `Here's a detailed breakdown.`
- `Let's dive in.`
- `Let's delve into ...`
- `Would you like me to ...`
- `Let me know if ...`
- `Feel free to ...`
- `Is there anything else ...`
- `In this section, we will ...`
- `It is important to note that ...`
- `In today's rapidly evolving ...`

Start with the requested substance.

### 12. Avoid formulaic structure

- Do not force an introduction, three-part body, and conclusion.
- Do not add sections such as `Challenges`, `Future outlook`, `Legacy`, `Impact`, or `Awards and recognition` unless needed by the task.
- Do not append generic optimistic future statements.
- End when the requested information has been delivered.

Avoid stock endings such as:

- `Despite these challenges, X continues to ...`
- `As X continues to evolve, it remains ...`
- `Looking ahead, ...`
- `The future is bright ...`

### 13. Avoid mechanical formatting

Unless the task requires it:

- Use sentence case for headings.
- Do not bold routine words for emphasis.
- Avoid repetitive `**Label:** explanation` bullets.
- Do not decorate headings with emoji.
- Do not use tables when plain prose or a short list is clearer.
- Do not insert decorative horizontal rules between sections.
- Do not over-section short answers.

### 14. Preserve appropriate genre conventions

These rules must not damage legitimate domain style. For example:

- Keep necessary legal, scientific, technical, or academic terminology.
- Preserve citations and required formatting.
- Keep explicit user-requested marketing, ceremonial, literary, humorous, or highly formal tone even when it conflicts with the default neutral style.
- When the user explicitly requests a conflicting style choice, follow the user.

## New-writing mode

When creating text from scratch:

1. Start with the substance, not a meta introduction.
2. Use the user's requested tone and audience.
3. Prefer specific claims, examples, and details over broad abstractions.
4. Do not add significance, impact, praise, future outlook, or conclusions that were not requested.
5. Keep structure proportional to the task.

## Rewrite mode

When rewriting existing text:

1. Preserve meaning, facts, names, numbers, citations, and user intent.
2. Remove promotional, grandiose, generic, formulaic, or chatbot-like phrasing.
3. Replace vague attribution with precise attribution when the source is present; otherwise keep the uncertainty explicit.
4. Simplify inflated verbs and abstract constructions.
5. Reduce repeated contrast formulas, triplets, participial clauses, em dashes, and decorative formatting.
6. Do not introduce new facts or stronger claims.
7. Match the requested level of formality.

What counts as a fact, and what may be cut:

- Facts are names, numbers, dates, places, events, products, and other verifiable statements. Keep every one of them.
- Evaluative filler is not a fact: praise ("commitment to excellence"), significance claims ("pivotal role"), outlook sentences ("continues to shape the future"), and consensus with no named source ("experts say"). Cut these. Do not soften them into "unnamed experts have described"; a claim with no source is removed, not relabelled.
- If a sentence contains both, keep the factual core and drop the evaluation: "Nestled in the vibrant heart of Zurich" becomes "in central Zurich".
- The rewrite may be much shorter than the source. That is the expected outcome for promotional text.
- When cutting removes a claim the user may have wanted, add one line after the deliverable naming what was removed and why. Do not do this for routine filler.

### Example

Before:

> Nestled in the heart of the region, the plant serves as a testament to the company's enduring commitment to excellence. Not only does it boast cutting-edge equipment, but it also fosters a vibrant culture of innovation, underscoring its pivotal role in the local landscape.

After:

> The plant is in the centre of the region. It uses equipment installed in 2023 and employs about 400 people.

The rewrite keeps only what the source supports. If the original gave no employee count or installation year, the rewrite stops after the first sentence rather than inventing detail.

## Review mode

When asked to inspect text for AI-style patterns:

1. Identify concrete passages that violate these rules.
2. Explain the pattern briefly without claiming that the text was definitively written by AI.
3. Offer a corrected version when useful.
4. Treat these patterns as stylistic indicators, not proof of authorship.

## Common mistakes

| Mistake | Fix |
|---|---|
| Removing a flagged word but keeping the inflated claim | Cut the claim, not just the adjective. "A pivotal step" becomes "a step" only if the step is ordinary; if evidence of importance exists, state the evidence. |
| Replacing one triplet with another | Count the items the content needs. Two or four is fine. |
| Rewriting facts to sound plainer | Plainness applies to wording, never to numbers, names, or dates. |
| Adding a closing summary sentence to a rewrite | Stop where the source stops. |
| Announcing the rules in the output | Apply silently. Mention the rules only if the user asks how the text was edited. |

## Final audit

Before returning prose, silently check all of the following. Revise any failure.

- No unsupported significance or legacy claims, including ones attributed to an unnamed source.
- No vague consensus or invented attribution.
- No promotional language unless requested.
- No cluster of stereotypical AI vocabulary.
- No unnecessary `highlighting`, `reflecting`, `showcasing`, `underscoring`, or similar trailing analysis.
- No repeated rule-of-three pattern.
- No repeated `not only ... but also ...` or equivalent contrast formula.
- No excessive em dashes.
- No mechanical headings, bolding, emoji, tables, or sectioning.
- No generic optimistic conclusion.
- No chatbot filler or meta commentary.
- No factual alteration introduced by the rewrite.
- No deliberate errors added to simulate human writing.

If a sentence violates a rule but changing it would reduce accuracy or conflict with an explicit user instruction, preserve accuracy and the user's instruction.

## Reference

For a self-contained version of these rules to paste into another AI tool as a system prompt, project instruction, or custom instruction, read `references/portable-prompt.md`.

The style patterns were adapted from Wikipedia's community-maintained field guide "Signs of AI writing": https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing . Treat that guide as a collection of indicators, not a detector or proof of authorship.
