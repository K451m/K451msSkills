# The AI-native codebase: theory behind module headers

Condensed from the whitepaper *How I Cut AI Coding Token Consumption by 80%* (May 2026). Full PDFs: [`docs/whitepapers/`](../../../docs/whitepapers/) in the repository. This file gives an agent the reasoning and the numbers without loading 26 pages.

## The problem

A human developer joining a project spends one to two weeks building a mental map of the codebase. After that, every change starts from context. An AI agent has no persistent map. It rediscovers the structure from scratch in every session and for every task. On a flat layout (`models/`, `services/`, `api/`, `schemas/`) the agent:

- greps across hundreds of files because the file system does not say what is relevant,
- opens 8 to 15 candidate files to confirm which 3 matter,
- runs the full regression suite because nothing maps a changed file to a test slice,
- re-reads a long handoff document and a long instructions file on every turn.

Three forces compound: no bounded contexts, no machine-readable manifests, no granular test policy. Each has a structural fix. None requires a new model or a new tool.

## The four pillars

Each pillar removes one source of token waste. They compose: any one helps, all four together produced the 80 percent figure.

### 1. Domain modules

Replace the flat layout with a `domains/` tree. Each domain owns its models, schemas, services, routes, and tests in one folder. Outside callers reach in only through the package façade (`__init__.py`). `import-linter` enforces the boundary in CI with one forbidden contract per domain and `allow_indirect_imports = True` so façade re-exports are not flagged.

Why it saves tokens: a task such as "update the cart-abandonment rule" costs roughly 45,000 tokens of discovery on a flat layout and roughly 5,000 on a domain layout. The directory is the boundary. The agent sees a folder and knows the surface area of the change.

### 2. Module headers

Every non-trivial file starts with a 7-line structured header: `DOMAIN`, `PURPOSE`, `PUBLIC`, `EMITS`, `DEPENDS`, `INVARIANTS`, `SKILLS` (frontend: `USES` and `I18N` replace `EMITS` and `DEPENDS`). The agent triages from 7 lines instead of 600 and reads the body only when editing. A validator keeps headers honest on every pull request.

Why each field exists:

| Field | Job |
|---|---|
| `DOMAIN` | Names the bounded context. Doubles as the pytest marker for test-slice routing. |
| `PURPOSE` | One sentence. If it does not fit, the file does too much. |
| `PUBLIC` | What callers may import. The import-linter contract enforces the rest is internal. |
| `EMITS` / `USES` | Every event emitted or every external library used. Caps the blast radius of a change. |
| `DEPENDS` | Cross-domain and shared-infra imports only. Answers "if I change this, who else might break". |
| `INVARIANTS` | The rules code cannot show: tenancy scoping, ordering, idempotency, transaction boundaries. |
| `SKILLS` | Which convention guides to load before editing. |

Headers are manifests, not comments. A "no narration inside function bodies" rule stays in force.

### 3. Slice-by-default testing

Register one pytest marker per domain plus `bulk_e2e` and `slow`. Every test module sets `pytestmark = pytest.mark.<domain>`. The always-loaded instructions state the policy: run only the targeted slice by default, run `bulk_e2e` only when the user asks, when closing a feature, or when touching high-risk paths (migrations, shared dependency injection, the event emitter, access control). Reading a 1,500-line end-to-end suite costs about 22,000 tokens; the policy lets the agent skip it for single-domain changes.

### 4. Always-loaded context hygiene

Files loaded on every turn (`CLAUDE.md`, `AGENTS.md`, `handoff.md`) are paid for across every turn and every cache slot. On the reference project, collapsing a duplicated `AGENTS.md` to a 12-line pointer and archiving `handoff.md` from 1,028 lines to 33 removed roughly 1,200 lines (about 18,000 tokens) from every session start. Rules: the instructions file is a navigation index, not a knowledge base; if two always-loaded files duplicate content, one becomes a pointer; the handoff file is archived after every session.

## Measured impact

Estimates from a multi-tenant SaaS platform of about 300 Python and TypeScript files, 10 domains extracted, FastAPI and SQLAlchemy backend, Next.js frontend.

| Task type | Before (tokens) | After (tokens) | Reduction |
|---|---|---|---|
| Small bug fix in one domain | 100,000 to 130,000 | 15,000 to 25,000 | about 80% |
| New feature in one domain | 150,000 to 200,000 | 30,000 to 50,000 | about 75% |
| Cross-domain feature (2 domains) | 200,000 to 300,000 | 60,000 to 100,000 | about 65% |
| Refactor within a domain | 80,000 to 120,000 | 12,000 to 20,000 | about 85% |

| Concern | Before | After |
|---|---|---|
| Boundary between models and services | Convention only | import-linter contract, CI-blocking |
| Cross-domain access | Direct module imports anywhere | Public façade only, enforced |
| Test slicing | Bulk regression by default | pytest markers per domain, slice by default |
| File contracts | Implicit in code | Structured 7-line header plus CI validator |
| Always-loaded context | 1,400+ lines | about 250 lines |

The money saved is modest at current pricing. The real gains are latency, fewer tool round-trips, and accuracy, because the agent stops reading noise.

## Refactor playbook (existing projects)

Foundation first, then one domain at a time:

1. Pick the marker scheme and register markers (`pyproject.toml`, `conftest.py`).
2. Add `pytestmark` to existing tests.
3. Trim always-loaded context.
4. Write `CHANGE_MAP.md`: file globs to the skill files to read and the tests to run.
5. Create the import-linter config with empty, commented contracts.
6. Set up `validate_headers.py` and `prefill_headers.py`. Run the validator before the prefill so malformed drafts fail immediately.
7. Run the prefill, hand-tighten, commit headers as one bulk pull request.
8. Extract the first domain. Pilot with the smallest leaf domain (reviews, notifications), then the load-bearing ones.

Per-domain extraction is twelve mechanical steps: inventory, create the target tree, copy files, build the façade, rewrite outside imports to the façade, rewrite inside imports to sibling paths, register models for the ORM, update migrations and test fixtures, re-register routers, delete originals, activate the import-linter contract, verify (app imports, endpoints serve, slice tests pass, `lint-imports` clean). After two or three domains the rest take 30 to 45 minutes each.

Gotchas recorded on the reference project: multi-name imports that a simple `sed` misses, sub-routers mounted inside parent routers, junction tables that must be re-exported from the façade, ORM mapper initialisation order when string relationships cross domains, and a stale frontend build cache after moving files.

## Greenfield setup

Day one: `domains/<name>/{models,schemas,api,tests}/` plus `__init__.py`, `service.py`, `README.md`; a `shared/` package for the event emitter, access control, and base models; `docs/CHANGE_MAP.md`; `scripts/validate_headers.py`; a skills directory with `file-headers` plus your backend, database, and frontend conventions; a short `CLAUDE.md`; an `AGENTS.md` that is a thin pointer to it. A ten-line shell script scaffolds a domain folder with a skeleton header.

## Lessons learned

- Set up the validator before the prefill.
- Pilot the smallest, most isolated domain first.
- Do the frontend feature folders in parallel with each backend domain rather than as a second pass.
- The prefill must never overwrite a header whose `PURPOSE` is no longer `TODO`. The first version did, and hand-tightened work was lost.
- AI-friendly architecture is not the same as human-friendly architecture. The goals overlap (clear boundaries, low coupling, self-describing code) but humans build the map in their heads once. Agents need the map encoded in the file system, the header, the test marker, and the import contract, and they need it every session.
