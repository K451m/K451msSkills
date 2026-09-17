#!/usr/bin/env python3
"""[skills/file-headers/scripts/validate_headers.py]
DOMAIN:     tooling
PURPOSE:    Validate structured module headers across a codebase and fail CI on missing or malformed ones.
PUBLIC:     parse_header, validate_file, main
EMITS:      —
DEPENDS:    —
INVARIANTS: exit code 1 on any violation; never modifies files; header must start within the first 5 non-blank lines.
SKILLS:     file-headers
"""
from __future__ import annotations

import argparse
import fnmatch
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

PY_FIELDS = ["DOMAIN", "PURPOSE", "PUBLIC", "EMITS", "DEPENDS", "INVARIANTS", "SKILLS"]
TS_FIELDS = ["DOMAIN", "PURPOSE", "PUBLIC", "USES", "I18N", "SKILLS"]
FIELD_RE = re.compile(r"^([A-Z0-9_]+):\s*(.*)$")
PATH_RE = re.compile(r"^\[([^\]]+)\]\s*$")
EMPTY_MARKERS = {"—", "-", "–", "none", "n/a"}

DEFAULT_INCLUDE = ["**/*.py", "**/*.ts", "**/*.tsx", "**/*.go", "**/*.java", "**/*.kt", "**/*.cs"]
DEFAULT_EXCLUDE = [
    "**/tests/**", "**/test_*.py", "**/*_test.py", "**/*.test.ts", "**/*.test.tsx", "**/*.spec.ts",
    "**/alembic/**", "**/migrations/**", "**/node_modules/**", "**/.venv/**", "**/venv/**",
    "**/dist/**", "**/build/**", "**/.next/**", "**/components/ui/**", "**/__pycache__/**",
    "**/*.d.ts", "**/conftest.py",
]


@dataclass
class Header:
    path_label: str | None
    fields: dict[str, str] = field(default_factory=dict)
    order: list[str] = field(default_factory=list)


@dataclass
class Violation:
    file: Path
    message: str

    def __str__(self) -> str:
        return f"{self.file}: {self.message}"


def _strip_comment(line: str) -> str:
    s = line.strip()
    for prefix in ("/**", "/*", "*/", "*", "//", "#", '"""', "'''"):
        if s.startswith(prefix):
            s = s[len(prefix):].strip()
    return s.rstrip("*/").rstrip()


def parse_header(text: str, max_lines: int = 40) -> Header | None:
    """Return the parsed header, or None if the file does not start with one."""
    lines = text.splitlines()[:max_lines]
    header = Header(path_label=None)
    started = False
    current: str | None = None
    lead_in = 0
    for raw in lines:
        s = _strip_comment(raw)
        if not started:
            if not s or raw.startswith("#!") or raw.startswith("# -*-") or raw.startswith("# coding"):
                lead_in += 1
                if lead_in > 5:
                    return None
                continue
            m = PATH_RE.match(s)
            if m:
                header.path_label = m.group(1)
                started = True
                continue
            m = FIELD_RE.match(s)
            if m and m.group(1) in set(PY_FIELDS) | set(TS_FIELDS):
                started = True
            else:
                return None
        m = FIELD_RE.match(s)
        if m and m.group(1) in set(PY_FIELDS) | set(TS_FIELDS):
            current = m.group(1)
            header.fields[current] = m.group(2).strip()
            header.order.append(current)
            continue
        if current and raw.startswith((" ", "\t", " *")) and s and not s.startswith(("import", "from ")):
            header.fields[current] = (header.fields[current] + " " + s).strip()
            continue
        if current and (not s or raw.strip() in ('"""', "'''", "*/")):
            break
        if current:
            break
    return header if header.fields else None


def _split_list(value: str) -> list[str]:
    value = re.sub(r"\([^)]*\)", "", value)  # drop parenthetical annotations
    value = value.split("#", 1)[0]
    return [v.strip() for v in value.split(",") if v.strip() and v.strip().lower() not in EMPTY_MARKERS]


def validate_file(path: Path, domains: set[str] | None, skills: set[str] | None) -> list[Violation]:
    text = path.read_text(encoding="utf-8", errors="replace")
    header = parse_header(text)
    out: list[Violation] = []
    if header is None:
        return [Violation(path, "missing module header")]
    is_ts = path.suffix in {".ts", ".tsx", ".js", ".jsx"}
    required = TS_FIELDS if is_ts else PY_FIELDS
    for f in required:
        if f not in header.fields:
            out.append(Violation(path, f"missing field {f}"))
    if header.path_label is None:
        out.append(Violation(path, "first header line must be [relative/path] label"))
    if [f for f in header.order if f in required] != [f for f in required if f in header.order]:
        out.append(Violation(path, f"fields out of order; expected {', '.join(required)}"))
    purpose = header.fields.get("PURPOSE", "")
    if not purpose or purpose.upper().startswith("TODO"):
        out.append(Violation(path, "PURPOSE is empty or TODO"))
    elif not purpose.rstrip().endswith("."):
        out.append(Violation(path, "PURPOSE must be one sentence ending with a period"))
    elif len(re.findall(r"[.!?](\s|$)", purpose)) > 1:
        out.append(Violation(path, "PURPOSE has more than one sentence; split the module or tighten the sentence"))
    domain = header.fields.get("DOMAIN", "").split("#", 1)[0].strip()
    if not domain:
        out.append(Violation(path, "DOMAIN is empty"))
    elif domains is not None and domain not in domains:
        out.append(Violation(path, f"DOMAIN '{domain}' is not registered (known: {', '.join(sorted(domains))})"))
    if "PUBLIC" in header.fields and not _split_list(header.fields["PUBLIC"]):
        out.append(Violation(path, "PUBLIC is empty; list the exported names or skip the header for a private file"))
    emits = _split_list(header.fields.get("EMITS", ""))
    if len(emits) > 6:
        out.append(Violation(path, f"EMITS lists {len(emits)} events; more than ~5 means the file does too much"))
    if skills is not None:
        for s in _split_list(header.fields.get("SKILLS", "")):
            if s not in skills:
                out.append(Violation(path, f"SKILLS references unknown skill '{s}'"))
    return out


def _matches(path: Path, patterns: list[str]) -> bool:
    p = path.as_posix()
    return any(fnmatch.fnmatch(p, pat) or fnmatch.fnmatch("/" + p, pat) for pat in patterns)


def _load_domains(args: argparse.Namespace) -> set[str] | None:
    if args.domains:
        return {d.strip() for d in args.domains.split(",") if d.strip()}
    if args.pyproject:
        try:
            import tomllib  # Python 3.11+
        except ModuleNotFoundError:  # pragma: no cover
            print("tomllib unavailable; pass --domains instead", file=sys.stderr)
            return None
        data = tomllib.loads(Path(args.pyproject).read_text(encoding="utf-8"))
        markers = data.get("tool", {}).get("pytest", {}).get("ini_options", {}).get("markers", [])
        found = {m.split(":", 1)[0].strip() for m in markers}
        return found - {"slow", "bulk_e2e"} | {"shared", "platform", "tooling"}
    return None


def _load_skills(args: argparse.Namespace) -> set[str] | None:
    if not args.skills_dir:
        return None
    root = Path(args.skills_dir)
    names: set[str] = set()
    for p in root.glob("*"):
        if p.is_dir() and (p / "SKILL.md").exists():
            names.add(p.name)
        elif p.suffix == ".md":
            names.add(p.stem)
    return names


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Validate structured module headers (see the file-headers skill).")
    ap.add_argument("roots", nargs="*", default=["."], help="directories or files to scan")
    ap.add_argument("--include", action="append", help="glob to include (repeatable); default covers py/ts/tsx/go/java/kt/cs")
    ap.add_argument("--exclude", action="append", help="glob to exclude (repeatable); added to the built-in exclusions")
    ap.add_argument("--min-lines", type=int, default=30, help="files shorter than this are skipped (default 30)")
    ap.add_argument("--domains", help="comma-separated registered domain names")
    ap.add_argument("--pyproject", help="read domain names from pytest markers in this pyproject.toml")
    ap.add_argument("--skills-dir", help="directory holding skills; SKILLS entries must exist there")
    ap.add_argument("--quiet", action="store_true", help="print only the summary line")
    args = ap.parse_args(argv)

    include = args.include or DEFAULT_INCLUDE
    exclude = DEFAULT_EXCLUDE + (args.exclude or [])
    domains = _load_domains(args)
    skills = _load_skills(args)

    files: list[Path] = []
    for root in args.roots:
        rp = Path(root)
        candidates = [rp] if rp.is_file() else [p for p in rp.rglob("*") if p.is_file()]
        for p in candidates:
            if _matches(p, include) and not _matches(p, exclude):
                files.append(p)

    violations: list[Violation] = []
    checked = 0
    for f in sorted(set(files)):
        text = f.read_text(encoding="utf-8", errors="replace")
        if len([l for l in text.splitlines() if l.strip()]) < args.min_lines:
            continue
        if f.name in {"__init__.py", "index.ts", "index.tsx"} and "import" not in text and "export" not in text:
            continue
        checked += 1
        violations.extend(validate_file(f, domains, skills))

    if not args.quiet:
        for v in violations:
            print(v)
    print(f"checked {checked} files, {len(violations)} violation(s)")
    return 1 if violations else 0


if __name__ == "__main__":
    sys.exit(main())
