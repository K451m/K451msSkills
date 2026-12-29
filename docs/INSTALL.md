# Installation guide

Every skill in this repository is a folder under `skills/` with a `SKILL.md` in the open [Agent Skills](https://agentskills.io/specification) format. Any tool that supports the format can use it. This guide covers the common tools one by one, then gives a directory cheat sheet for everything else.

Skill names:

- `file-headers`
- `natural-writing-guardrails`
- `security-audit`

Repository: `https://github.com/K451m/K451msSkills`

## Contents

1. [Claude Code](#1-claude-code)
2. [OpenAI Codex (CLI, IDE extension, ChatGPT)](#2-openai-codex)
3. [Cursor](#3-cursor)
4. [GitHub Copilot (CLI, VS Code, coding agent)](#4-github-copilot)
5. [Gemini CLI](#5-gemini-cli)
6. [Windsurf](#6-windsurf)
7. [OpenCode](#7-opencode)
8. [Cline](#8-cline)
9. [Google Antigravity](#9-google-antigravity)
10. [Any other tool: the `npx skills` installer](#10-any-other-tool-the-npx-skills-installer)
11. [Tools without skill support: the portable prompt](#11-tools-without-skill-support)
12. [Directory cheat sheet](#directory-cheat-sheet)
13. [Project-level versus personal install](#project-level-versus-personal-install)
14. [Verifying the install](#verifying-the-install)
15. [Updating and uninstalling](#updating-and-uninstalling)
16. [Troubleshooting](#troubleshooting)

---

## 1. Claude Code

### Option A: plugin marketplace (recommended)

Inside a Claude Code session:

```text
/plugin marketplace add K451m/K451msSkills
/plugin install file-headers@k451m-skills
/plugin install natural-writing-guardrails@k451m-skills
/plugin install security-audit@k451m-skills
```

Restart the session or run `/reload-plugins`. The skills appear as `/file-headers`, `/natural-writing-guardrails` and `/security-audit`, and Claude also loads them automatically when the description matches the task.

Update later with:

```text
/plugin marketplace update k451m-skills
/plugin update file-headers@k451m-skills
```

### Option B: personal skills directory

```bash
git clone https://github.com/K451m/K451msSkills ~/.claude/k451m-skills
mkdir -p ~/.claude/skills
ln -s ~/.claude/k451m-skills/skills/file-headers ~/.claude/skills/file-headers
ln -s ~/.claude/k451m-skills/skills/natural-writing-guardrails ~/.claude/skills/natural-writing-guardrails
ln -s ~/.claude/k451m-skills/skills/security-audit ~/.claude/skills/security-audit
```

Windows (PowerShell, run as a user who may create symlinks, or copy instead of linking):

```powershell
git clone https://github.com/K451m/K451msSkills "$env:USERPROFILE\.claude\k451m-skills"
New-Item -ItemType Directory -Force "$env:USERPROFILE\.claude\skills" | Out-Null
Copy-Item -Recurse "$env:USERPROFILE\.claude\k451m-skills\skills\*" "$env:USERPROFILE\.claude\skills\"
```

### Option C: project skills (shared with your team through git)

From the root of your repository:

```bash
mkdir -p .claude/skills
git submodule add https://github.com/K451m/K451msSkills .claude/k451m-skills
ln -s ../k451m-skills/skills/file-headers .claude/skills/file-headers
```

or simply copy the `skills/file-headers` folder into `.claude/skills/` and commit it.

Tip for `file-headers`: add the two "Working with files" lines from the skill's *Adopting headers in a project* section to your `CLAUDE.md` so the header-first rule is loaded on every turn.

---

## 2. OpenAI Codex

Codex reads skills from `~/.agents/skills/` (personal) and `.agents/skills/` (per repository). It also reads the optional `agents/openai.yaml` that ships with each skill for display name and invocation policy.

### Personal install

```bash
git clone https://github.com/K451m/K451msSkills ~/.agents/k451m-skills
mkdir -p ~/.agents/skills
ln -s ~/.agents/k451m-skills/skills/file-headers ~/.agents/skills/file-headers
ln -s ~/.agents/k451m-skills/skills/natural-writing-guardrails ~/.agents/skills/natural-writing-guardrails
ln -s ~/.agents/k451m-skills/skills/security-audit ~/.agents/skills/security-audit
```

### Per-repository install

```bash
mkdir -p .agents/skills
cp -r /path/to/K451msSkills/skills/file-headers .agents/skills/
```

### Using the skills

- Type `$file-headers`, `$natural-writing-guardrails` or `$security-audit` in the Codex CLI or IDE extension to invoke explicitly.
- Run `/skills` to open the picker.
- Implicit invocation is on: Codex picks the skill when your request matches the description.
- In ChatGPT (with Codex skills enabled) use `@file-headers`.

Restart Codex after adding skills; it scans the skills tree at startup.

---

## 3. Cursor

Cursor (2.4 and later) loads skills from `.cursor/skills/`, `.agents/skills/` (project) and `~/.cursor/skills/`, `~/.agents/skills/` (global).

### One-liner

```bash
npx skills add K451m/K451msSkills -a cursor -g        # global
npx skills add K451m/K451msSkills -a cursor           # this project only
```

### Manual

```bash
git clone https://github.com/K451m/K451msSkills ~/.cursor/k451m-skills
mkdir -p ~/.cursor/skills
ln -s ~/.cursor/k451m-skills/skills/file-headers ~/.cursor/skills/file-headers
ln -s ~/.cursor/k451m-skills/skills/natural-writing-guardrails ~/.cursor/skills/natural-writing-guardrails
ln -s ~/.cursor/k451m-skills/skills/security-audit ~/.cursor/skills/security-audit
```

Open *Cursor Settings > Rules & Skills* to confirm they appear. The agent selects a skill when the description matches; you can also ask for it by name.

---

## 4. GitHub Copilot

Copilot skills work in the Copilot CLI, VS Code agent mode, the Copilot coding agent, Copilot code review, and the Copilot app. Project locations: `.github/skills/`, `.agents/skills/`, `.claude/skills/`. Personal locations: `~/.copilot/skills/`, `~/.agents/skills/`.

### With the GitHub CLI (2.80 or later)

```bash
gh skill install K451m/K451msSkills file-headers
gh skill install K451m/K451msSkills natural-writing-guardrails
gh skill install K451m/K451msSkills security-audit
```

Add `--scope user` for a personal install, `--agent copilot` to target a specific agent, and `--pin <tag>` to pin a version. `gh skill install K451m/K451msSkills --all` installs everything.

### Manual

```bash
mkdir -p .github/skills
cp -r /path/to/K451msSkills/skills/* .github/skills/
git add .github/skills && git commit -m "chore: add K451m agent skills"
```

Committing to `.github/skills/` makes the skills available to the Copilot coding agent working on that repository.

---

## 5. Gemini CLI

Gemini CLI discovers skills in `~/.gemini/skills/`, `~/.agents/skills/` (user) and `.gemini/skills/`, `.agents/skills/` (workspace).

### With the built-in installer

```bash
gemini skills install https://github.com/K451m/K451msSkills --path skills/file-headers
gemini skills install https://github.com/K451m/K451msSkills --path skills/natural-writing-guardrails
gemini skills install https://github.com/K451m/K451msSkills --path skills/security-audit
```

Add `--scope workspace` to install into the current project instead of your user profile. If your Gemini CLI version does not accept `--path`, clone the repo and use `gemini skills link ./K451msSkills/skills/file-headers`.

### Inside a session

```text
/skills list
/skills reload
```

---

## 6. Windsurf

Windsurf's Cascade agent reads `.agents/skills/` in the project and `~/.agents/skills/` globally (older builds also read `.windsurf/skills/`).

```bash
npx skills add K451m/K451msSkills -a windsurf -g
```

or copy `skills/*` into `~/.agents/skills/`. Restart Windsurf, then ask Cascade to "use the file-headers skill".

---

## 7. OpenCode

OpenCode loads `.opencode/skills/`, `.claude/skills/`, `.agents/skills/` (project) and `~/.config/opencode/skills/`, `~/.claude/skills/`, `~/.agents/skills/` (global). If you already installed for Claude Code or Codex under one of those paths, OpenCode sees the skills with no extra step.

```bash
npx skills add K451m/K451msSkills -a opencode -g
```

---

## 8. Cline

Cline reads `.agents/skills/` and `~/.agents/skills/` (skills support is behind an experimental flag in some versions; enable it in Cline settings).

```bash
npx skills add K451m/K451msSkills -a cline -g
```

---

## 9. Google Antigravity

Antigravity reads `.agents/skills/` in the workspace and `~/.agents/skills/` globally.

```bash
npx skills add K451m/K451msSkills -a antigravity -g
```

---

## 10. Any other tool: the `npx skills` installer

The [skills CLI](https://skills.sh) knows the skill directory of more than twenty agents and symlinks one copy of each skill into all of them.

```bash
# list what the repo offers
npx skills add K451m/K451msSkills --list

# install all skills for every detected agent, globally
npx skills add K451m/K451msSkills --all -g

# install one skill for two agents
npx skills add K451m/K451msSkills -s file-headers -a claude-code,codex -g

# copy instead of symlink (useful on Windows without developer mode)
npx skills add K451m/K451msSkills --all -g --copy
```

Update later with `npx skills update`.

---

## 11. Tools without skill support

For ChatGPT projects, Claude.ai projects, Microsoft 365 Copilot, Notion AI, or any chat tool with a "custom instructions" box, paste the contents of [`skills/natural-writing-guardrails/references/portable-prompt.md`](../skills/natural-writing-guardrails/references/portable-prompt.md) as the system or project instruction. It is a self-contained version of the writing rules.

For `file-headers`, paste the *Format* and *Field rules* sections of [`skills/file-headers/SKILL.md`](../skills/file-headers/SKILL.md) into your project instructions, or reference the header format from your `CLAUDE.md` or `AGENTS.md`.

---

## Directory cheat sheet

| Tool | Project-level | Personal (global) | Invoke |
|---|---|---|---|
| Claude Code | `.claude/skills/` | `~/.claude/skills/` | `/file-headers` or automatic |
| OpenAI Codex | `.agents/skills/` | `~/.agents/skills/` | `$file-headers`, `/skills` |
| Cursor | `.cursor/skills/`, `.agents/skills/` | `~/.cursor/skills/`, `~/.agents/skills/` | automatic, or by name |
| GitHub Copilot | `.github/skills/`, `.agents/skills/`, `.claude/skills/` | `~/.copilot/skills/`, `~/.agents/skills/` | automatic |
| Gemini CLI | `.gemini/skills/`, `.agents/skills/` | `~/.gemini/skills/`, `~/.agents/skills/` | automatic, `/skills` |
| Windsurf | `.agents/skills/` | `~/.agents/skills/` | by name |
| OpenCode | `.opencode/skills/`, `.claude/skills/`, `.agents/skills/` | `~/.config/opencode/skills/`, `~/.claude/skills/`, `~/.agents/skills/` | automatic |
| Cline | `.agents/skills/` | `~/.agents/skills/` | automatic |
| Antigravity | `.agents/skills/` | `~/.agents/skills/` | automatic |

`~/.agents/skills/` is the cross-tool location. Installing there once covers Codex, Cursor, Copilot, Gemini CLI, Windsurf, OpenCode, Cline and Antigravity. Claude Code needs its own `~/.claude/skills/` or the plugin marketplace.

## Project-level versus personal install

- **Personal** (home directory): the skill follows you into every repository. Best for `natural-writing-guardrails`.
- **Project-level** (inside the repository, committed to git): every teammate and every CI agent gets the same skill. Best for `file-headers`, because the header format is a team convention and the validator runs in CI.

You can do both. Project-level wins when names collide.

## Verifying the install

Ask your agent:

> Which skills do you have available? Describe the file-headers skill in one sentence.

It should name the skill and paraphrase the description. Then try a real task:

> Add a module header to `src/services/billing.py` following the file-headers skill.

For the validator, from the repository you installed into:

```bash
python <skills-dir>/file-headers/scripts/validate_headers.py --help
python scripts/validate_skills.py      # when working inside K451msSkills itself
```

## Updating and uninstalling

| Method | Update | Remove |
|---|---|---|
| Claude Code marketplace | `/plugin marketplace update k451m-skills` then `/plugin update <name>@k451m-skills` | `/plugin uninstall <name>@k451m-skills` |
| `gh skill` | `gh skill update` | `gh skill remove <name>` |
| `npx skills` | `npx skills update` | `npx skills remove <name>` |
| `gemini skills` | reinstall | `gemini skills uninstall <name>` |
| git clone + symlink | `git -C <clone-dir> pull` | delete the symlink |

## Troubleshooting

**The skill does not appear.** Restart the tool. Most tools scan skill directories at startup only. Check that the path ends in `<name>/SKILL.md` with `SKILL.md` in upper case and that `name:` in the frontmatter matches the folder name.

**Symlinks fail on Windows.** Enable Developer Mode (Settings > System > For developers) or copy the folder instead of linking. `npx skills add ... --copy` does this for you.

**Claude Code says the marketplace is unknown.** Run `/plugin marketplace add K451m/K451msSkills` first; the marketplace name is `k451m-skills`.

**The agent ignores the skill.** Descriptions drive automatic selection. Ask for the skill by name once, or, for Claude Code, add a line in `CLAUDE.md` such as "Use the file-headers skill whenever you create or edit a module."

**`validate_headers.py` reports every file as missing a header.** Check the `--include` globs match your file extensions and that the header is the first thing in the file after an optional shebang.
