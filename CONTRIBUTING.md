# Contributing

Thanks for taking the time. This repository is small on purpose; every skill in it has been used on real work before it was published.

## Adding or changing a skill

1. One folder per skill under `skills/<name>/` with a `SKILL.md`. The `name` in the frontmatter must equal the folder name and follow the [Agent Skills spec](https://agentskills.io/specification) (lowercase, digits, single hyphens, max 64 characters).
2. The `description` starts with `Use when` and lists triggering situations, not a summary of the workflow. Under 1024 characters.
3. Keep `SKILL.md` under 500 lines. Heavy reference material goes in `references/`, runnable helpers in `scripts/`.
4. Include one worked example and a short "what this is not for" or "common mistakes" section.
5. If the skill should show up in Codex or ChatGPT with a friendly name, add `agents/openai.yaml` with `interface.display_name` and `interface.short_description`.
6. Register the skill in `.claude-plugin/marketplace.json` as its own plugin entry (`"source": "./"`, `"strict": false`, `"skills": ["./skills/<name>"]`).
7. Run the checks:

```bash
python scripts/validate_skills.py
python skills/file-headers/scripts/validate_headers.py skills/file-headers/scripts scripts --domains tooling --skills-dir skills
claude plugin validate . --strict     # if you have Claude Code installed
```

8. Before opening the pull request, test the skill the way an agent would use it: install it locally, give an agent a realistic task that should trigger it, and confirm the output follows the skill. Mention what you tested in the pull request.

## Style

Prose in this repository follows the `natural-writing-guardrails` skill. Plain verbs, no inflated claims, no filler. Commit messages use `type(scope): description`.

## Reporting problems

Open an issue with the tool you used (Claude Code, Codex, Cursor, ...), the skill, what you asked, and what happened.
