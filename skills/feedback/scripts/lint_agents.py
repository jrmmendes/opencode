#!/usr/bin/env python3
"""Lint agent frontmatter against the OpenCode V2 schema.

Catches the regressions that silently break an agent: V1 keys mixed into a V2
file, invalid permission action/effect, missing steps cap, duplicate resource
rules, and descriptions that blow the always-on budget.

    python3 lint_agents.py [--config ~/.config/opencode] [--json]
Exit 0 = clean, 1 = violations.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

FRONT_RE = re.compile(r"^---\s*\n(.*?)\n---\s*\n?", re.S)
ALLOWED_MODES = {"primary", "subagent", "all"}
ALLOWED_EFFECTS = {"allow", "deny", "ask"}
BASE_ACTIONS = {
    "*", "read", "edit", "write", "patch", "glob", "grep", "shell", "subagent",
    "question", "skill", "webfetch", "websearch", "external_directory", "execute",
    "browser", "list", "lsp", "todowrite", "task",
}
V1_ONLY = {"name", "permission", "tools", "temperature", "prompt", "disable", "maxSteps", "top_p"}
REQUIRED_STEPS = {"plan-zed", "reviewer", "verifier", "researcher", "prover", "scribe", "audit"}
# orchestrator fica fora: é sessão longa por design, sem cap de chamadas.
DESC_LIMIT = 400


def action_ok(action):
    if action in BASE_ACTIONS:
        return True
    # MCP tool: <server>_<tool> or <server>_*
    if re.fullmatch(r"[a-z][a-z0-9]*_[A-Za-z0-9_*]+", action or ""):
        return True
    # plugin tool names (MDPreview, TerminalE2E)
    if re.fullmatch(r"[A-Z][A-Za-z0-9]+", action or ""):
        return True
    return False


def parse_permissions(lines):
    """Parse the permissions list from raw frontmatter lines."""
    perms = []
    current = None
    for line in lines:
        m = re.match(r"^\s*-\s*action:\s*(\S+)\s*$", line)
        if m:
            current = {"action": m.group(1)}
            perms.append(current)
            continue
        m = re.match(r"^\s*-\s*(\w+):\s*(.+?)\s*$", line)
        if m and current is not None and not m.group(1) == "action":
            current[m.group(1)] = m.group(2).strip().strip('"')
            continue
        m = re.match(r"^\s+(resource|effect):\s*(.+?)\s*$", line)
        if m and current is not None:
            current[m.group(1)] = m.group(2).strip().strip('"')
    return perms


def front_lines(block):
    return block.splitlines()


def check_agent(path):
    text = path.read_text(encoding="utf-8", errors="replace")
    m = FRONT_RE.match(text)
    name = path.stem
    issues = []
    if not m:
        return [f"{name}: sem frontmatter"]
    block = m.group(1)
    lines = front_lines(block)

    keys = [ln.split(":", 1)[0].strip() for ln in lines if re.match(r"^[A-Za-z_][\w-]*:", ln)]
    for key in keys:
        if key in V1_ONLY:
            issues.append(f"{name}: campo V1 proibido em arquivo V2: {key}")

    mode = next((ln.split(":", 1)[1].strip() for ln in lines if ln.startswith("mode:")), None)
    if mode not in ALLOWED_MODES:
        issues.append(f"{name}: mode inválido: {mode!r}")

    desc = next((ln.split(":", 1)[1].strip() for ln in lines if ln.startswith("description:")), "")
    desc = desc.strip('"')
    if not desc:
        issues.append(f"{name}: description vazia")
    elif len(desc) > DESC_LIMIT:
        issues.append(f"{name}: description {len(desc)} > {DESC_LIMIT} chars")

    steps = next((ln.split(":", 1)[1].strip() for ln in lines if ln.startswith("steps:")), None)
    if name in REQUIRED_STEPS and not (steps or "").isdigit():
        issues.append(f"{name}: steps cap ausente (exigido para este agente)")
    if steps is not None and not (steps.isdigit() and int(steps) > 0):
        issues.append(f"{name}: steps inválido: {steps!r}")

    perms = parse_permissions(lines)
    seen = {}
    for p in perms:
        action, resource, effect = p.get("action"), p.get("resource", "*"), p.get("effect")
        if not action_ok(action):
            issues.append(f"{name}: action desconhecida: {action!r} (permissão ignorada)")
        if effect not in ALLOWED_EFFECTS:
            issues.append(f"{name}: effect inválido em {action}: {effect!r}")
        if action and "resource" not in p:
            issues.append(f"{name}: {action} sem resource")
        key = (action, resource)
        if key in seen and seen[key] != effect:
            issues.append(f"{name}: {action} {resource} declarado 2x ({seen[key]} -> {effect})")
        seen[key] = effect

    # escrever no artefato revisado e ainda rodar shell = revisor que muta
    if name in {"reviewer", "verifier", "prover"}:
        for p in perms:
            if p.get("action") == "shell" and p.get("effect") in {"allow", "ask"} and name != "prover":
                issues.append(f"{name}: shell {p.get('effect')} — revisor não deve executar shell")
            if p.get("action") == "edit" and p.get("effect") == "allow" and p.get("resource") == "*":
                issues.append(f"{name}: edit allow em * — revisor escreve no artefato que revisa")
    return issues


def main(argv=None):
    ap = argparse.ArgumentParser(description="Lint agent frontmatter (V2).")
    ap.add_argument("--config", default="~/.config/opencode")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)

    root = Path(args.config).expanduser() / "agents"
    issues = []
    agents = sorted(root.glob("*.md"))
    for path in agents:
        issues.extend(check_agent(path))

    if args.json:
        print(json.dumps({"agents": len(agents), "issues": issues}, ensure_ascii=False, indent=2))
    else:
        print(f"agents={len(agents)} issues={len(issues)}")
        for issue in issues:
            print(f"  - {issue}")
    return 1 if issues else 0


if __name__ == "__main__":
    raise SystemExit(main())
