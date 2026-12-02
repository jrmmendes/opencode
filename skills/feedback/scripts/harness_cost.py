#!/usr/bin/env python3
"""Always-on context cost of the harness, measured in bytes (not opinions).

Counts what every session pays before doing any work: AGENTS.md, each agent's
system prompt, every visible skill description. No network, no model calls.

    python3 harness_cost.py --config ~/.config/opencode --json
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

FRONT_RE = re.compile(r"^---\s*\n(.*?)\n---\s*\n?", re.S)
KEY_RE = re.compile(r"^([A-Za-z_][\w-]*):\s*(.*)$")


def split_front(text):
    m = FRONT_RE.match(text)
    if not m:
        return {}, text
    return parse_front(m.group(1)), text[m.end() :]


def parse_front(block):
    """Minimal YAML: top-level scalars, block scalars and inline lists."""
    data = {}
    lines = block.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        m = KEY_RE.match(line)
        if not m:
            i += 1
            continue
        key, rest = m.group(1), m.group(2).strip()
        if rest in {">", "|", ">-", "|-"}:
            i += 1
            buf = []
            while i < len(lines) and (not KEY_RE.match(lines[i]) or lines[i].startswith(" ")):
                buf.append(lines[i].strip())
                i += 1
            data[key] = " ".join(x for x in buf if x)
            continue
        data[key] = rest.strip().strip('"').strip("'")
        i += 1
    return data


def est_tokens(n):
    return int(round(n / 4))


def scan_agents(root):
    out = []
    folder = root / "agents"
    if not folder.is_dir():
        return out
    for path in sorted(folder.glob("*.md")):
        text = path.read_text(encoding="utf-8", errors="replace")
        front, body = split_front(text)
        out.append(
            {
                "id": path.stem,
                "mode": front.get("mode"),
                "model": front.get("model"),
                "steps_cap": int(front["steps"]) if str(front.get("steps", "")).isdigit() else None,
                "desc_bytes": len(front.get("description", "").encode()),
                "system_bytes": len(body.encode()),
                "total_bytes": len(text.encode()),
            }
        )
    return out


def scan_skills(root):
    out = []
    folder = root / "skills"
    if not folder.is_dir():
        return out
    for path in sorted(folder.glob("*/SKILL.md")):
        text = path.read_text(encoding="utf-8", errors="replace")
        front, body = split_front(text)
        meta = front.get("metadata") or ""
        has_scripts = (path.parent / "scripts").is_dir()
        autoinvoke = not re.search(r"autoinvoke:\s*false", text)
        out.append(
            {
                "id": path.parent.name,
                "desc_bytes": len(front.get("description", "").encode()),
                "body_bytes": len(body.encode()),
                "total_bytes": len(text.encode()),
                "has_scripts": has_scripts,
                "autoinvoke": autoinvoke,
                "wrapper": bool(re.search(r"`/[a-z0-9-]+`", body)) and not has_scripts and len(body) < 2000,
                "meta": meta[:60],
            }
        )
    return out


def dup_blocks(root):
    """Normalized lines repeated across skills/commands: paid duplication."""
    seen = {}
    for pattern in ("skills/*/SKILL.md", "commands/*.md"):
        for path in root.glob(pattern):
            for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
                norm = " ".join(line.split()).strip().lower()
                if len(norm) < 60 or norm.startswith(("#", "-", "*", "|", ">", "```")):
                    continue
                seen.setdefault(norm, set()).add(str(path.relative_to(root)))
    dups = {k: sorted(v) for k, v in seen.items() if len(v) > 1}
    return dups


def main(argv=None):
    ap = argparse.ArgumentParser(description="Measure always-on harness context.")
    ap.add_argument("--config", default="~/.config/opencode")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)

    root = Path(args.config).expanduser()
    agents = scan_agents(root)
    skills = scan_skills(root)
    agents_md = root / "AGENTS.md"
    agents_md_bytes = len(agents_md.read_bytes()) if agents_md.exists() else 0

    skill_desc = sum(s["desc_bytes"] for s in skills)
    skill_auto_desc = sum(s["desc_bytes"] for s in skills if s["autoinvoke"])
    dup = dup_blocks(root)
    ref = next((a for a in agents if a["id"] == "orchestrator"), agents[-1] if agents else None)
    base = agents_md_bytes + skill_auto_desc + (ref["system_bytes"] if ref else 0)

    per_agent = []
    for a in agents:
        always_on = agents_md_bytes + a["system_bytes"] + skill_auto_desc
        per_agent.append({**a, "always_on_bytes": always_on, "always_on_est_tokens": est_tokens(always_on)})
    per_agent.sort(key=lambda a: -a["always_on_bytes"])

    totals = {
        "agents": len(agents),
        "skills": len(skills),
        "autoinvoke_skills": sum(1 for s in skills if s["autoinvoke"]),
        "wrapper_skills": sum(1 for s in skills if s["wrapper"]),
        "agents_md_bytes": agents_md_bytes,
        "skill_desc_bytes": skill_desc,
        "skill_body_bytes": sum(s["body_bytes"] for s in skills),
        "dup_blocks": len(dup),
        "dup_extra_bytes": sum(len(k) * (len(v) - 1) for k, v in dup.items()),
        "always_on_bytes": base,
        "always_on_est_tokens": est_tokens(base),
        "reference_agent": ref["id"] if ref else None,
        "missing_steps_cap": sum(1 for a in agents if a["steps_cap"] is None),
    }
    payload = {"config": str(root), "totals": totals, "agents": per_agent, "skills": skills}
    if args.json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0

    print(f"always-on: {totals['always_on_bytes']}B (~{totals['always_on_est_tokens']} tokens)")
    print(f"skills {totals['skills']} (autoinvoke {totals['autoinvoke_skills']}, wrappers {totals['wrapper_skills']})"
          f"  desc {totals['skill_desc_bytes']}B  body {totals['skill_body_bytes']}B")
    print(f"agents {totals['agents']}  sem steps cap: {totals['missing_steps_cap']}")
    print(f"blocos duplicados: {totals['dup_blocks']} (~{totals['dup_extra_bytes']}B pagos a mais)")
    print("\npor agente (system bytes):")
    for a in per_agent[:8]:
        print(f"  {a['id']:<16} system={a['system_bytes']:>6}B  desc={a['desc_bytes']:>5}B  steps={a['steps_cap']}")
    if dup:
        print("\nduplicacoes (top 5):")
        for k, v in list(dup.items())[:5]:
            print(f"  {v[0]} == {v[1:]} :: {k[:70]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
