#!/usr/bin/env python3
"""Detect harness drift: procedures duplicated across skills, commands, agents.

Each procedure must live in exactly one place. Precedence: plugin > skill >
command > agent. This lint turns that rule into an exit code.

    python3 harness_drift.py [--config ~/.config/opencode] [--json]
Exit 0 = clean, 1 = drift found.
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

WRAPPER_RE = re.compile(r"^run the `/[a-z0-9-]+`", re.I)
CMD_REF_RE = re.compile(r"`/([a-z0-9-]+)`")
DESC_LIMIT = 400
SHORT_SKILL_LINES = 25
SIMILARITY_LIMIT = 0.6
LONG_COMMAND_LINES = 60
BUILTIN_COMMANDS = {
    "health", "reload", "help", "init", "models", "agents", "sessions", "config",
    "doctor", "undo", "redo", "share", "export", "compact", "new", "editor",
    "exit", "theme", "status", "login", "logout", "nome",
}


def front_and_body(text):
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n?", text, re.S)
    return (m.group(1), text[m.end():]) if m else ("", text)


def description(front):
    m = re.search(r"^description:\s*(.+)$", front, re.M)
    if not m:
        return ""
    val = m.group(1).strip()
    if val in {">", "|", ">-", "|-"}:
        return ""
    return val.strip('"')


def shingles(text, n=5):
    words = re.findall(r"[a-z0-9_]+", text.lower())
    return {tuple(words[i : i + n]) for i in range(len(words) - n + 1)}


def jaccard(a, b):
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Lint harness duplication drift.")
    ap.add_argument("--config", default="~/.config/opencode")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)

    root = Path(args.config).expanduser()
    issues = []
    warnings = []

    skills = {}
    for path in sorted(root.glob("skills/*/SKILL.md")):
        sid = path.parent.name
        text = path.read_text(encoding="utf-8", errors="replace")
        front, body = front_and_body(text)
        has_scripts = (path.parent / "scripts").is_dir()
        skills[sid] = {"path": path, "body": body, "front": front, "lines": len(body.splitlines()), "scripts": has_scripts}
        desc = description(front)
        if len(desc) > DESC_LIMIT:
            issues.append(f"{sid}: description {len(desc)} > {DESC_LIMIT} chars")
        if any(WRAPPER_RE.search(ln) for ln in body.splitlines() if not ln.lstrip().startswith(("|", "`", ">"))):
            issues.append(f"{sid}: wrapper ('Run the /...') — procedimento deve viver no comando")
        if not has_scripts and skills[sid]["lines"] < SHORT_SKILL_LINES and not any(WRAPPER_RE.search(ln) for ln in body.splitlines() if not ln.lstrip().startswith(("|", "`", ">"))):
            warnings.append(f"{sid}: {skills[sid]['lines']} linhas sem scripts/ — skill ou stub?")

    commands = {}
    for path in sorted(root.glob("commands/*.md")):
        text = path.read_text(encoding="utf-8", errors="replace")
        front, body = front_and_body(text)
        commands[path.stem] = {"path": path, "body": body, "lines": len(body.splitlines())}
        if len(body.splitlines()) > LONG_COMMAND_LINES and (root / "skills" / path.stem).is_dir():
            issues.append(f"{path.stem}: comando longo e skill homonima — duplicacao")

    # procedure duplicated between a skill and a command
    pairs = []
    for sid, s in skills.items():
        for cid, c in commands.items():
            sim = jaccard(shingles(s["body"]), shingles(c["body"]))
            if sim >= SIMILARITY_LIMIT:
                pairs.append((round(sim, 2), sid, cid))
                issues.append(f"{sid} ~ {cid}: similaridade {sim:.2f} >= {SIMILARITY_LIMIT}")

    # the research contract lives in skills/research-run; commands must not copy it
    for cid, c in commands.items():
        if "Derive a short slug" in c["body"] or "Derive a short slug" in c["body"].lower().title():
            issues.append(f"{cid}: contrato de slug duplicado — vive em skills/research-run")

    # commands referenced by a skill that do not exist
    for sid, s in skills.items():
        for ref in set(CMD_REF_RE.findall(s["body"])):
            if ref and ref not in commands and ref not in BUILTIN_COMMANDS:
                warnings.append(f"{sid}: referencia comando inexistente /{ref}")

    payload = {
        "skills": len(skills),
        "commands": len(commands),
        "similar_pairs": pairs,
        "issues": issues,
        "warnings": warnings,
    }
    if args.json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(f"skills={len(skills)} commands={len(commands)} pares_similares={len(pairs)} issues={len(issues)} warnings={len(warnings)}")
        for issue in issues:
            print(f"  - {issue}")
        for warn in warnings:
            print(f"  ~ {warn}")
    return 1 if issues else 0


if __name__ == "__main__":
    raise SystemExit(main())
