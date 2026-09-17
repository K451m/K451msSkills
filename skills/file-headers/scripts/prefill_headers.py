#!/usr/bin/env python3
"""[skills/file-headers/scripts/prefill_headers.py]
DOMAIN:     tooling
PURPOSE:    Draft structured module headers from imports, exports, docstrings and event calls so humans only tighten.
PUBLIC:     draft_header, prefill_file, main
EMITS:      —
DEPENDS:    —
INVARIANTS: idempotent: never overwrites a header whose PURPOSE is not TODO unless --force; dry-run by default.
SKILLS:     file-headers
"""
from __future__ import annotations

import argparse
import ast
import fnmatch
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from validate_headers import DEFAULT_EXCLUDE, parse_header  # noqa: E402

EMIT_RE = re.compile(r"emit(?:_event)?\(\s*['\"]([a-z0-9_.-]+)['\"]", re.I)
I18N_RE = re.compile(r"\bt\(\s*['\"]([a-zA-Z0-9_.-]+)['\"]")
TS_EXPORT_RE = re.compile(r"^export\s+(?:default\s+)?(?:async\s+)?(?:function|const|class|type|interface|enum)\s+([A-Za-z0-9_]+)", re.M)
TS_IMPORT_RE = re.compile(r"^import\s+.*?from\s+['\"]([^'\"]+)['\"]", re.M)


def _domain_from_path(path: Path, root: Path) -> str:
    parts = path.relative_to(root).parts
    for anchor in ("domains", "features"):
        if anchor in parts:
            i = parts.index(anchor)
            if i + 1 < len(parts) - 1:
                return parts[i + 1]
    return "TODO"


def _python_facts(text: str) -> dict[str, list[str] | str]:
    facts: dict[str, list[str] | str] = {"public": [], "depends": [], "doc": ""}
    try:
        tree = ast.parse(text)
    except SyntaxError:
        return facts
    doc = ast.get_docstring(tree) or ""
    facts["doc"] = doc.strip().splitlines()[0].strip() if doc.strip() else ""
    public: list[str] = []
    all_names: list[str] | None = None
    depends: list[str] = []
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and not node.name.startswith("_"):
            public.append(node.name)
        elif isinstance(node, ast.Assign):
            for t in node.targets:
                if isinstance(t, ast.Name) and t.id == "__all__" and isinstance(node.value, (ast.List, ast.Tuple)):
                    all_names = [e.value for e in node.value.elts if isinstance(e, ast.Constant)]
                elif isinstance(t, ast.Name) and t.id == "router":
                    public.append("router")
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            mod = node.module if isinstance(node, ast.ImportFrom) else node.names[0].name
            if mod and re.search(r"(^|\.)(domains|shared)\.", mod + "."):
                depends.append(re.sub(r"^app\.", "", mod))
    facts["public"] = all_names if all_names is not None else public
    facts["depends"] = sorted(set(depends))
    return facts


def draft_header(path: Path, root: Path, text: str) -> str:
    rel = path.relative_to(root).as_posix()
    domain = _domain_from_path(path, root)
    emits = sorted(set(EMIT_RE.findall(text)))
    dash = "—"
    if path.suffix in {".ts", ".tsx"}:
        public = TS_EXPORT_RE.findall(text)
        uses = sorted({m for m in TS_IMPORT_RE.findall(text) if not m.startswith(".")})[:8]
        i18n = sorted({k.rsplit(".", 1)[0] + ".*" if "." in k else k for k in I18N_RE.findall(text)})
        lines = [
            f"/**",
            f" * [{rel}]",
            f" * DOMAIN:  {domain}",
            f" * PURPOSE: TODO: one sentence.",
            f" * PUBLIC:  {', '.join(public) or 'TODO'}",
            f" * USES:    {', '.join(uses) or dash}",
            f" * I18N:    {', '.join(i18n) or dash}",
            f" * SKILLS:  frontend-design",
            f" */",
        ]
        return "\n".join(lines) + "\n"
    facts = _python_facts(text)
    purpose = f"TODO: {facts['doc']}" if facts["doc"] else "TODO: one sentence."
    lines = [
        '"""' + f"[{rel}]",
        f"DOMAIN:     {domain}",
        f"PURPOSE:    {purpose}",
        f"PUBLIC:     {', '.join(facts['public']) or 'TODO'}",
        f"EMITS:      {', '.join(emits) or dash}",
        f"DEPENDS:    {', '.join(facts['depends']) or dash}",
        f"INVARIANTS: TODO",
        f"SKILLS:     backend-conventions",
        '"""',
    ]
    return "\n".join(lines) + "\n"


def _strip_existing_docstring(text: str) -> str:
    """Remove a leading module docstring (Python) or leading block comment (TS) so the draft replaces it."""
    m = re.match(r'\s*(?:#![^\n]*\n)?\s*("""|\'\'\')[\s\S]*?\1\s*\n?', text)
    if m and text.lstrip().startswith(('"""', "'''", "#!")):
        return text[m.end():]
    m = re.match(r"\s*/\*\*[\s\S]*?\*/\s*\n?", text)
    if m:
        return text[m.end():]
    return text


def prefill_file(path: Path, root: Path, force: bool) -> str | None:
    text = path.read_text(encoding="utf-8", errors="replace")
    existing = parse_header(text)
    if existing and not force:
        purpose = existing.fields.get("PURPOSE", "")
        if purpose and not purpose.upper().startswith("TODO"):
            return None  # hand-tightened header; leave it alone
    body = _strip_existing_docstring(text) if existing or text.lstrip().startswith(('"""', "'''", "/**")) else text
    shebang = ""
    if text.startswith("#!"):
        shebang, _, body = text.partition("\n")
        shebang += "\n"
        body = _strip_existing_docstring(body)
    return shebang + draft_header(path, root, text) + body.lstrip("\n")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Draft module headers (see the file-headers skill). Dry-run unless --write.")
    ap.add_argument("root", help="source root; header paths are written relative to it")
    ap.add_argument("--include", action="append", default=None, help="glob to include (default: **/*.py, **/*.ts, **/*.tsx)")
    ap.add_argument("--exclude", action="append", default=None, help="glob to exclude (repeatable)")
    ap.add_argument("--min-lines", type=int, default=30)
    ap.add_argument("--write", action="store_true", help="modify files; otherwise print planned changes")
    ap.add_argument("--force", action="store_true", help="overwrite hand-tightened headers too (dangerous)")
    args = ap.parse_args(argv)

    root = Path(args.root).resolve()
    include = args.include or ["**/*.py", "**/*.ts", "**/*.tsx"]
    exclude = DEFAULT_EXCLUDE + (args.exclude or [])
    changed = skipped = 0
    for p in sorted(root.rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(root).as_posix()
        if not any(fnmatch.fnmatch(rel, g) for g in include) or any(fnmatch.fnmatch(rel, g) or fnmatch.fnmatch("/" + rel, g) for g in exclude):
            continue
        text = p.read_text(encoding="utf-8", errors="replace")
        if len([l for l in text.splitlines() if l.strip()]) < args.min_lines:
            continue
        new = prefill_file(p, root, args.force)
        if new is None:
            skipped += 1
            continue
        changed += 1
        if args.write:
            p.write_text(new, encoding="utf-8")
            print(f"drafted  {rel}")
        else:
            print(f"would draft  {rel}")
    print(f"{'drafted' if args.write else 'would draft'} {changed} file(s), kept {skipped} hand-tightened header(s)")
    if not args.write and changed:
        print("re-run with --write to apply")
    return 0


if __name__ == "__main__":
    sys.exit(main())
