#!/usr/bin/env python3
"""[scripts/validate_skills.py]
DOMAIN:     tooling
PURPOSE:    Check every skills/*/SKILL.md against the Agent Skills specification and this repo's layout rules.
PUBLIC:     validate_skill, main
EMITS:      —
DEPENDS:    —
INVARIANTS: exit 1 on any error; no third-party dependencies so it runs in any CI image.
SKILLS:     file-headers
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")


def _frontmatter(text: str) -> dict[str, str] | None:
    if not text.startswith("---\n"):
        return None
    end = text.find("\n---", 4)
    if end == -1:
        return None
    fm: dict[str, str] = {}
    for line in text[4:end].splitlines():
        if not line or line.startswith((" ", "\t", "#")):
            continue
        if ":" in line:
            k, v = line.split(":", 1)
            fm[k.strip()] = v.strip().strip('"').strip("'")
    return fm


def validate_skill(skill_dir: Path) -> list[str]:
    errors: list[str] = []
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.exists():
        return [f"{skill_dir.name}: SKILL.md missing"]
    text = skill_md.read_text(encoding="utf-8")
    fm = _frontmatter(text)
    if fm is None:
        return [f"{skill_dir.name}: SKILL.md has no YAML frontmatter"]
    name = fm.get("name", "")
    desc = fm.get("description", "")
    if not name:
        errors.append(f"{skill_dir.name}: frontmatter 'name' missing")
    elif not NAME_RE.match(name) or len(name) > 64:
        errors.append(f"{skill_dir.name}: name '{name}' must be 1-64 chars, lowercase letters, digits and single hyphens")
    elif name != skill_dir.name:
        errors.append(f"{skill_dir.name}: name '{name}' does not match directory name")
    if not desc:
        errors.append(f"{skill_dir.name}: frontmatter 'description' missing")
    elif len(desc) > 1024:
        errors.append(f"{skill_dir.name}: description is {len(desc)} chars (max 1024)")
    elif not re.match(r"^Use when\b", desc):
        errors.append(f"{skill_dir.name}: description should start with 'Use when' so agents see the trigger first")
    body_lines = text.count("\n")
    if body_lines > 500:
        errors.append(f"{skill_dir.name}: SKILL.md is {body_lines} lines; keep under 500 and move detail to references/")
    for ref in re.findall(r"`((?:references|scripts|assets)/[^`]+)`", text):
        if not (skill_dir / ref).exists():
            errors.append(f"{skill_dir.name}: SKILL.md references missing file {ref}")
    yaml = skill_dir / "agents" / "openai.yaml"
    if yaml.exists() and "display_name" not in yaml.read_text(encoding="utf-8"):
        errors.append(f"{skill_dir.name}: agents/openai.yaml lacks interface.display_name")
    return errors


def validate_marketplace(skill_names: set[str]) -> list[str]:
    mp = ROOT / ".claude-plugin" / "marketplace.json"
    if not mp.exists():
        return [".claude-plugin/marketplace.json missing"]
    data = json.loads(mp.read_text(encoding="utf-8"))
    errors: list[str] = []
    for key in ("name", "owner", "plugins"):
        if key not in data:
            errors.append(f"marketplace.json: missing '{key}'")
    listed: set[str] = set()
    for p in data.get("plugins", []):
        for s in p.get("skills", []):
            path = (ROOT / s).resolve()
            if not (path / "SKILL.md").exists():
                errors.append(f"marketplace.json: plugin '{p.get('name')}' points to {s} which has no SKILL.md")
            listed.add(path.name)
    for missing in skill_names - listed:
        errors.append(f"marketplace.json: skill '{missing}' is not exposed by any plugin")
    return errors


def main() -> int:
    skills_root = ROOT / "skills"
    dirs = sorted(p for p in skills_root.iterdir() if p.is_dir())
    errors: list[str] = []
    for d in dirs:
        errors.extend(validate_skill(d))
    errors.extend(validate_marketplace({d.name for d in dirs}))
    for e in errors:
        print(f"ERROR {e}")
    print(f"validated {len(dirs)} skill(s), {len(errors)} error(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
