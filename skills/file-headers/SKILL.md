---
name: file-headers
description: Use when creating or editing a non-trivial source module (service, model, router, schema, worker, component, hook) in a codebase that uses structured module headers, when a project asks for AI-readable file manifests, or when a change alters a file's public surface, emitted events, cross-domain dependencies, or invariants. Also use when triaging an unfamiliar file before reading its body, or when a validator reports a missing, stale, or malformed header.
license: MIT
metadata:
  author: K451m
  version: "2.0"
  source: https://github.com/K451m/K451msSkills
---

# Module headers

## Overview

A 7-line structured header at the top of every non-trivial file tells an AI agent what it needs to triage the file: domain, purpose, public surface, side effects, dependencies, hidden rules, and which conventions govern it. **Read the header first, then decide whether you need the body.**

Headers are machine-readable manifests, not prose. A "default to no comments" rule for function bodies still applies. Headers replace the free-text module docstring, nothing else.

Theory and measured results: `references/ai-native-codebase.md`. Module headers are one of four pillars that cut per-task token use by roughly 70 to 85 percent on a 300-file production codebase.

## When to use

- Creating a new service, model, schema, router, worker, agent, component, hook, or API client file.
- Editing a file whose header exists: check whether `PUBLIC`, `EMITS`, `DEPENDS`, or `INVARIANTS` changed. If so, update the header in the same change.
- Opening a file to understand it: read the header. Read the body only if the header does not answer the question.
- A CI validator (`scripts/validate_headers.py`) reports a missing or malformed header.

When NOT to add a header:

- Files under 30 lines with a single helper or type.
- Tests. Their docstrings already describe them.
- Auto-generated files (migrations, generated clients, lockfiles).
- `__init__.py` or `index.ts` files that do not re-export anything.
- Third-party UI primitives copied into the repo (for example shadcn/ui components).

## Format: Python

Replace the module docstring with exactly this shape. Field names are uppercase, followed by a colon, values aligned with spaces.

```python
"""[<path relative to the app or package root>]
DOMAIN:     <marker>            # bounded context; must be a registered domain name
PURPOSE:    <one sentence>      # what this module owns. Plain English. Period at the end.
PUBLIC:     <symbol, ...>       # names callers should import. Everything else is internal.
EMITS:      <event_type, ...>   # exact event-type strings written to the event log, or "—"
DEPENDS:    <module, ...>       # cross-domain and shared-infra imports only
INVARIANTS: <constraint; ...>   # rules the code cannot show: tenancy scoping, idempotency, ordering, transactions
SKILLS:     <skill, ...>        # skill names (no extension) that govern this code
"""
```

### Example: service

```python
"""[domains/orders/service.py]
DOMAIN:     orders
PURPOSE:    Cart lifecycle, checkout transitions, order placement and cancellation.
PUBLIC:     create_cart, add_item, checkout, place_order, cancel_order, list_orders
EMITS:      cart.updated, order.placed, order.cancelled, order.fulfilled
DEPENDS:    shared.event_emitter, shared.access_control, domains.catalog (read-only inventory), domains.payments (charge)
INVARIANTS: tenant_id-scoped (RLS); checkout idempotent on (cart_id, request_id); totals snapshot at place_order.
SKILLS:     order-lifecycle, event-emission-taxonomy, backend-conventions
"""
```

More worked examples (model, router, component, hook): `references/header-examples.md`.

## Format: TypeScript / TSX

```tsx
/**
 * [<path relative to src/>]
 * DOMAIN:  <marker>
 * PURPOSE: <one sentence>
 * PUBLIC:  <exported component signature OR exported names>
 * USES:    <key libraries, hooks, services this file leans on>
 * I18N:    <namespace.* keys touched, or "—">
 * SKILLS:  <skill names>
 */
```

`USES` replaces `DEPENDS` and `EMITS`: frontend files consume libraries and hooks rather than emitting domain events. `I18N` lists message namespaces so a translation review knows where to look.

Other languages: keep the same field names inside the language's block comment (`/** */` for Java, Kotlin, C#; `//` per line for Go; `#` per line for Ruby and shell). The parser in `scripts/validate_headers.py` recognises `KEY:` at line start after stripping comment markers.

## Field rules

| Field | Rule | Failure sign |
|---|---|---|
| `DOMAIN` | One registered domain name. In pytest projects this is a registered marker in `pyproject.toml`. Otherwise the project keeps a list in `docs/DOMAINS.md` or `CHANGE_MAP.md`. Use `shared` or `platform` only for genuinely cross-cutting files. | A domain that exists nowhere else in the repo |
| `PURPOSE` | One sentence ending in a period. | Needing two sentences means the module does too much. Split it. |
| `PUBLIC` | Comma-separated identifiers actually exported: no `_` prefix, listed in `__all__` if present, imported by other modules. Models: list ORM classes. Schemas: list DTO classes. Routers: `router`. | Listing internal helpers |
| `EMITS` | Exact event-type strings (`order.placed`, not "order events"). `—` if the file writes no events. | More than about five events means the file does too much |
| `DEPENDS` | Only imports that cross a domain boundary or hit shared infrastructure. Never stdlib, ORM, validation library, or same-domain imports. | A long list that mirrors the import block |
| `INVARIANTS` | What the code cannot say for itself: tenancy scoping, idempotency keys, ordering guarantees, transaction boundaries, one-way state transitions. `—` if none. | Restating what a type signature already shows |
| `SKILLS` | Skill names without extension that the agent should load before editing this file. Each must exist in the project's skills directory. | A pointer to a skill that was renamed or deleted |

Conventions the examples show but that are easy to miss:

- The bracketed path on the first line is relative to the application package root and omits that root: `[domains/orders/service.py]`, not `[app/domains/orders/service.py]`. Frontend paths are relative to `src/`.
- `DEPENDS` entries drop the top-level package prefix: `shared.event_emitter`, not `app.shared.event_emitter`. A parenthetical after an entry says why the dependency exists: `domains.catalog (read-only inventory)`.
- Values start at column 13 (after `INVARIANTS: `) so the block reads as a table. Multiple invariants are separated by semicolons. Multi-line values are allowed: continuation lines are indented to align under the value.
- `SKILLS` may be `—` while a project has not yet written its convention skills. Do not point at `file-headers` itself; it governs the header, not the code.

## Adopting headers in a project

1. Decide the domain list. Register it where the project already lists bounded contexts (pytest markers, a `DOMAINS.md`, or the folder names under `domains/`).
2. Copy `scripts/validate_headers.py` into the project's `scripts/` folder and point it at the source roots and the domain list. Run it once to see the gap.
3. Copy `scripts/prefill_headers.py` and run it to draft headers from imports, `__all__`, and existing docstrings. Drafts carry `PURPOSE: TODO` until a human or agent tightens them. Re-running never overwrites a header whose `PURPOSE` is not `TODO`.
4. Tighten the drafts by domain, starting with the smallest domain. Commit per domain.
5. Wire the validator into CI on pull requests. From then on a stale or missing header fails the build.
6. Add two lines to the always-loaded project instructions (`CLAUDE.md`, `AGENTS.md`, or equivalent):

```markdown
## Working with files
1. Read the module header first. Do not read the body unless you need to edit it.
2. When you edit a file, update its header in the same change if PUBLIC, EMITS, DEPENDS, or INVARIANTS changed.
```

Required and optional locations, adapted from a FastAPI plus Next.js project: `references/header-examples.md`.

## What headers are not for

- Repeating what identifiers already say. `PURPOSE: Manages invoices.` is useless.
- Listing every import. `DEPENDS` is cross-domain only.
- Marketing copy. "Powerful, flexible service for..." is noise.
- A change log. Git owns history.
- TODOs. Use the debt register or an inline `# TODO:`.

A header that has degraded into any of these is fixed or deleted in the next edit.

## Common mistakes

| Mistake | Fix |
|---|---|
| Writing the header after the imports | The header is the first statement in the file, before any import. |
| Updating the body but not the header | A stale header misleads every future reader. Update both in the same commit. |
| `DEPENDS` copied from the import block | Keep only cross-domain and shared-infra entries. |
| `EMITS` with a category name | Use the exact event-type strings the code passes to the emitter. |
| Free-text `INVARIANTS` such as "handles edge cases" | Name the concrete rule: what is scoped, what key makes a write idempotent, which transition is one-way. |
| Adding headers to 10-line helpers | Skip files under 30 lines. Do not add ceremony. |

## Reference files

- `references/header-examples.md`: worked examples for service, model, router, component, and hook files, plus a required-versus-optional location table.
- `references/ai-native-codebase.md`: the four pillars (domain modules, module headers, slice-by-default testing, always-loaded context hygiene), measured impact, and the refactor playbook.
- `scripts/validate_headers.py`: CI validator. Run `python scripts/validate_headers.py --help`.
- `scripts/prefill_headers.py`: draft generator. Run `python scripts/prefill_headers.py --help`.
