<div align="center">

# K451m's Skills

**Production-tested Agent Skills for AI-assisted engineering.**
Drop-in for Claude Code, OpenAI Codex, Cursor, GitHub Copilot, Gemini CLI and every other tool that reads `SKILL.md`.

[![Agent Skills spec](https://img.shields.io/badge/Agent%20Skills-spec%20compliant-2ea44f)](https://agentskills.io/specification)
[![Skills](https://img.shields.io/badge/skills-3-blue)](#the-skills)
[![License: MIT](https://img.shields.io/badge/license-MIT-lightgrey)](LICENSE)
[![Validate skills](https://github.com/K451m/K451msSkills/actions/workflows/validate-skills.yml/badge.svg)](https://github.com/K451m/K451msSkills/actions/workflows/validate-skills.yml)

[Install](#install-in-60-seconds) · [The skills](#the-skills) · [The theory](#the-theory-cutting-ai-token-consumption-by-80) · [Whitepapers](docs/whitepapers/) · [Per-tool guide](docs/INSTALL.md)

</div>

---

## Why this repo exists

AI coding agents read far more than they need. On a flat codebase an agent greps hundreds of files, opens ten to confirm three, and re-runs the full regression suite because nothing tells it which slice matters. Every one of those tokens is paid for on every turn.

The skills here come from fixing that on a real multi-tenant SaaS platform of about 300 Python and TypeScript files. The measured result was a **70 to 85 percent reduction in tokens per task**, architectural boundaries that CI enforces instead of documentation that hopes, and prose output that stops sounding machine-written.

Each skill is small, tested in daily use, and follows the open [Agent Skills](https://agentskills.io) format, so one install works across tools.

## Install in 60 seconds

Pick your tool. Full instructions for nine tools, including manual paths and troubleshooting, are in [docs/INSTALL.md](docs/INSTALL.md).

<table>
<tr><th>Tool</th><th>Command</th></tr>
<tr><td><b>Claude Code</b></td><td>

```text
/plugin marketplace add K451m/K451msSkills
/plugin install file-headers@k451m-skills
/plugin install natural-writing-guardrails@k451m-skills
/plugin install security-audit@k451m-skills
```
</td></tr>
<tr><td><b>OpenAI Codex</b></td><td>

```bash
git clone https://github.com/K451m/K451msSkills ~/.agents/k451m-skills
ln -s ~/.agents/k451m-skills/skills/* ~/.agents/skills/
```
Then `$file-headers`, `$natural-writing-guardrails` or `$security-audit` in the prompt.
</td></tr>
<tr><td><b>Cursor</b></td><td>

```bash
npx skills add K451m/K451msSkills -a cursor -g
```
</td></tr>
<tr><td><b>GitHub Copilot</b></td><td>

```bash
gh skill install K451m/K451msSkills file-headers
gh skill install K451m/K451msSkills natural-writing-guardrails
gh skill install K451m/K451msSkills security-audit
```
</td></tr>
<tr><td><b>Gemini CLI</b></td><td>

```bash
gemini skills install https://github.com/K451m/K451msSkills --path skills/file-headers
gemini skills install https://github.com/K451m/K451msSkills --path skills/natural-writing-guardrails
gemini skills install https://github.com/K451m/K451msSkills --path skills/security-audit
```
</td></tr>
<tr><td><b>Any tool</b> (Windsurf, OpenCode, Cline, Antigravity, ...)</td><td>

```bash
npx skills add K451m/K451msSkills --all
```
</td></tr>
</table>

No package manager? Clone the repo and copy or symlink `skills/<name>` into your tool's skills directory. The directory list is in [docs/INSTALL.md](docs/INSTALL.md#directory-cheat-sheet).

## The skills

| Skill | What it gives your agent | Best for |
|---|---|---|
| [**file-headers**](skills/file-headers/SKILL.md) | A 7-line structured header at the top of every non-trivial file (`DOMAIN`, `PURPOSE`, `PUBLIC`, `EMITS`, `DEPENDS`, `INVARIANTS`, `SKILLS`) so the agent triages from 7 lines instead of 600. Ships with a CI validator and a prefill script that drafts headers from imports, exports and event calls. | Backend and frontend codebases where agents do most of the editing. Python and TypeScript first-class; any language with block comments works. |
| [**natural-writing-guardrails**](skills/natural-writing-guardrails/SKILL.md) | Strict rules that remove recurring AI-writing patterns (inflated significance, vague attribution, forced triplets, chatbot filler, decorative formatting) while preserving every fact. Includes a portable system prompt for tools without skill support. | Emails, documentation, reports, posts, summaries, and reviewing text for AI-style signals. |
| [**security-audit**](skills/security-audit/SKILL.md) | A 200-check security audit that asks you for six settings (mode, scope, exclusions, test target, priorities, previous report) and starts once you submit them. Writes `SECURITY_AUDIT_REPORT.md` with evidence and a status for every check. | Web applications and multi-tenant SaaS you are authorized to test. Includes specific checks for FastAPI, Next.js, MSSQL, PostgreSQL, Docker and Kubernetes. |

### file-headers in one picture

```python
"""[domains/orders/service.py]
DOMAIN:     orders
PURPOSE:    Cart lifecycle, checkout transitions, order placement and cancellation.
PUBLIC:     create_cart, add_item, checkout, place_order, cancel_order, list_orders
EMITS:      cart.updated, order.placed, order.cancelled, order.fulfilled
DEPENDS:    shared.event_emitter, shared.access_control, domains.catalog (read-only inventory)
INVARIANTS: tenant_id-scoped (RLS); checkout idempotent on (cart_id, request_id); totals snapshot at place_order.
SKILLS:     order-lifecycle, event-emission-taxonomy, backend-conventions
"""
```

The agent reads this and knows the bounded context, what it may import, what side effects a change has, who else might break, and which conventions to load. It opens the body only to edit.

Tooling that ships with the skill:

```bash
# fail CI on missing, stale or malformed headers
python skills/file-headers/scripts/validate_headers.py backend/app --pyproject backend/pyproject.toml --skills-dir .claude/skills

# draft headers for an existing codebase (dry-run, then --write); never overwrites a hand-tightened header
python skills/file-headers/scripts/prefill_headers.py backend/app
```

### natural-writing-guardrails in one picture

Before:

> Nestled in the heart of the region, the plant serves as a testament to the company's enduring commitment to excellence. Not only does it boast cutting-edge equipment, but it also fosters a vibrant culture of innovation.

After:

> The plant is in the centre of the region. It uses equipment installed in 2023 and employs about 400 people.

Nothing invented, nothing inflated, and the rules are applied silently.

### security-audit in one picture

The skill asks about each setting, shows the result for review, and waits for you to submit it. These are the defaults:

```text
MODE = assess
SCOPE = full
EXCLUSIONS = none
TEST_TARGET = local
PRIORITIES = auto
PREVIOUS_REPORT = none
```

In `assess` mode it changes no application code, configuration or infrastructure. All options are described in [settings.md](skills/security-audit/references/settings.md).

## The theory: cutting AI token consumption by 80%

Module headers are one of four pillars described in the whitepaper **How I Cut AI Coding Token Consumption by 80%** (May 2026). The others are domain modules with import-linter enforced façades, slice-by-default testing with one pytest marker per domain, and a strict diet for always-loaded context files.

| Task type | Before (tokens) | After (tokens) | Reduction |
|---|---|---|---|
| Small bug fix in one domain | 100k to 130k | 15k to 25k | about 80% |
| New feature in one domain | 150k to 200k | 30k to 50k | about 75% |
| Cross-domain feature | 200k to 300k | 60k to 100k | about 65% |
| Refactor within a domain | 80k to 120k | 12k to 20k | about 85% |

Read it:

- [Whitepaper (PDF)](docs/whitepapers/Whitepaper_AI_Native_Codebase.pdf): the four pillars, measured impact, templates for `CLAUDE.md`, `AGENTS.md`, import-linter contracts and a change map.
- [Field guide and runbook (PDF)](docs/whitepapers/Whitepaper_Runbook_AI_Native_Codebase.pdf): the same material as a step-by-step playbook.
- [Condensed version for agents (Markdown)](skills/file-headers/references/ai-native-codebase.md): what the skill loads on demand.

Discussion on LinkedIn:

- [Cutting AI coding token consumption by 80% with three structural changes](https://www.linkedin.com/feed/update/urn:li:activity:7458426049325088770/)
- [A 7-line manifest at the top of every file does more than any prompt-engineering trick](https://www.linkedin.com/feed/update/urn:li:activity:7462034825655390208/)

## Repository layout

```text
K451msSkills/
├── .claude-plugin/marketplace.json    # Claude Code marketplace manifest
├── skills/
│   ├── file-headers/
│   │   ├── SKILL.md                   # the skill
│   │   ├── agents/openai.yaml         # Codex / ChatGPT metadata
│   │   ├── references/                # worked examples + condensed whitepaper
│   │   └── scripts/                   # validate_headers.py, prefill_headers.py
│   ├── natural-writing-guardrails/
│   │   ├── SKILL.md
│   │   ├── agents/openai.yaml
│   │   └── references/portable-prompt.md
│   └── security-audit/
│       ├── SKILL.md                   # settings questions and workflow
│       ├── agents/openai.yaml
│       └── references/                # dialog texts, settings, workflow, checklist, report format, sources
├── docs/
│   ├── INSTALL.md                     # per-tool installation guide
│   └── whitepapers/                   # the two PDFs
└── scripts/validate_skills.py         # CI: frontmatter and layout checks
```

Every skill follows the [Agent Skills specification](https://agentskills.io/specification): `name` matches the folder, `description` says when to trigger, optional material lives in `references/` and `scripts/` and loads only when needed.

## Contributing

Issues and pull requests are welcome. Run `python scripts/validate_skills.py` before opening a pull request; CI runs the same check plus `claude plugin validate`. New skills need a `SKILL.md` whose description starts with the triggering conditions, one worked example, and a note on what the skill is not for.

## About

Built and maintained by [@K451m](https://github.com/K451m), who leads business applications and AI at Calibrium and ships agentic AI workflows, AI-ready data platforms, and the DevOps around them. These skills are the conventions that survived contact with a production codebase.

Questions or war stories from applying the pattern to your own codebase are welcome in the [issues](https://github.com/K451m/K451msSkills/issues) or under the LinkedIn posts above.

## License

[MIT](LICENSE). The whitepapers in `docs/whitepapers/` are shared for reading and citation; please link rather than re-host.
