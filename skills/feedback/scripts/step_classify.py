#!/usr/bin/env python3
"""Classify every tool step of a run into target / analysis / paperwork / unknown.

Read-only over the session DB (via session_core). Deterministic: rules come
from step_rules.json, not from a prompt. Emits JSON for run_report.py.

A "run" is a root session plus its descendants (subagent children).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import session_core as sc  # noqa: E402


def glob_to_re(glob: str) -> re.Pattern:
    out = []
    i = 0
    while i < len(glob):
        ch = glob[i]
        if ch == "*":
            if glob[i : i + 2] == "**":
                out.append(".*")
                i += 2
                if i < len(glob) and glob[i] == "/":
                    i += 1
                continue
            out.append("[^/]*")
        elif ch == "?":
            out.append("[^/]")
        else:
            out.append(re.escape(ch))
        i += 1
    return re.compile("^" + "".join(out) + "$")


def norm_path(value, root):
    if not value:
        return ""
    p = str(value)
    if root and p.startswith(root.rstrip("/") + "/"):
        p = p[len(root.rstrip("/")) + 1 :]
    if p.startswith("./"):
        p = p[2:]
    return p


def load_rules(path):
    with open(path, encoding="utf-8") as fh:
        rules = json.load(fh)
    for rule in rules["rules"]:
        if "command_regex" in rule:
            rule["_command"] = re.compile(rule["command_regex"])
        if "path_regex" in rule:
            rule["_path"] = re.compile(rule["path_regex"])
        if "status_regex" in rule:
            rule["_status"] = re.compile(rule["status_regex"])
        if "error_regex" in rule:
            rule["_error"] = re.compile(rule["error_regex"])
    return rules


def error_text(part):
    err = part.get("error")
    if not err:
        return ""
    return err if isinstance(err, str) else json.dumps(err, ensure_ascii=False)


def path_of(part):
    inp = part.get("input") or {}
    for key in ("path", "filePath", "file", "pattern"):
        if isinstance(inp.get(key), str):
            return inp[key]
    return ""


def command_of(part):
    inp = part.get("input") or {}
    return inp.get("command") or inp.get("cmd") or ""


def classify(parts, rules, root, targets):
    target_res = [glob_to_re(t) for t in targets]
    repeated = Counter()
    git_inspect = 0
    counts = Counter()
    steps = []
    first_subagent = None
    for idx, part in enumerate(parts):
        tool = part["tool"]
        path = norm_path(path_of(part), root)
        command = command_of(part)
        status = (part.get("status") or "").lower()
        err = error_text(part)
        category = None
        rule_id = None

        # repeat-sensitive rules first
        if path:
            repeated[path] += 1
        if tool in {"read", "grep", "glob"} and path and repeated[path] >= rules["repeats"]["read_path_from"]:
            category, rule_id = "paperwork", "paperwork-repeat-read"
        elif tool == "shell" and re.match(r"^git (status|diff|log|show|branch|rev-parse)\b", command):
            git_inspect += 1
            if git_inspect >= rules["repeats"]["git_inspect_from"]:
                category, rule_id = "paperwork", "paperwork-git-inspect"

        for rule in rules["rules"]:
            if category:
                break
            if tool not in rule["tool"]:
                continue
            checks = []
            if rule.get("path_in_targets"):
                checks.append(any(rx.match(path) for rx in target_res))
            if "_command" in rule:
                checks.append(bool(rule["_command"].match(command)))
            if "_path" in rule:
                checks.append(bool(rule["_path"].search(path or command)))
            if "_status" in rule:
                checks.append(bool(rule["_status"].match(status)) and (not rule.get("_error") or bool(rule["_error"].search(err))))
            if checks and all(checks) or (not checks and rule["tool"]):
                category, rule_id = rule["category"], rule["id"]

        if category is None:
            category, rule_id = "unknown", "fallback"

        if tool == "subagent" and first_subagent is None:
            first_subagent = idx
        if tool == "subagent" and category == "analysis":
            prompt = (part.get("input") or {}).get("prompt") or ""
            if any(t.split("/")[-1] in prompt for t in targets):
                category, rule_id = "target", "target-subagent"

        counts[category] += 1
        steps.append({"i": idx, "tool": tool, "category": category, "rule": rule_id, "path": path[:120], "seq": part.get("seq")})

    return counts, steps, first_subagent


def main(argv=None):
    ap = argparse.ArgumentParser(description="Classify a run's steps.")
    ap.add_argument("--session", required=True, help="root session id")
    ap.add_argument("--db", default=sc.DEFAULT_DB)
    ap.add_argument("--rules", default=str(Path(__file__).with_name("step_rules.json")))
    ap.add_argument("--targets", nargs="*", default=None, help="declared target globs")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--steps", action="store_true", help="include per-step rows")
    args = ap.parse_args(argv)

    rules = load_rules(args.rules)
    con = sc.connect(args.db)
    sc.ensure_supported(con)
    root = args.session
    ids = sc.session_tree(con, root)
    meta = sc.load_meta(con, [root]).get(root) or {}
    root_dir = meta.get("directory") or ""

    parts = sc.load_tool_parts(con, ids, prefer_v2=True)
    parts = [p for p in parts if p["session"] in ids]

    targets = args.targets or []
    declared_by = "arg" if targets else "derived"
    if not targets:
        import os
        paths = []
        for p in parts:
            if p["tool"] in {"edit", "write", "patch"}:
                path = norm_path(path_of(p), root_dir)
                if path and not re.search(r"(^|/)(\.plans|\.feedbacks)/", path):
                    paths.append(path)
        if len(paths) > 3 and root_dir and all(os.path.isabs(x) is False for x in paths[:1]):
            common = os.path.commonpath([os.path.dirname(x) or "." for x in paths])
            if common and common != ".":
                targets = [f"{common}/**"]
        if not targets:
            seen = []
            for path in paths:
                if path not in seen:
                    seen.append(path)
            targets = seen[:10]

    counts, steps, first_subagent = classify(parts, rules, root_dir, targets)
    total = sum(counts.values())

    tokens = {"input": 0, "output": 0, "cache_read": 0, "cache_write": 0}
    for row in sc.timeline(con, ids, prefer_v2=True):
        if row["type"] == "assistant" and row["tokens"]:
            for key in tokens:
                tokens[key] += row["tokens"].get(key, 0)

    anomalies = []
    local_before = first_subagent if first_subagent is not None else total
    if local_before > 3:
        anomalies.append({"kind": "no-priming", "ref": str(local_before), "detail": "local calls before first subagent"})
    repeats = Counter(s["path"] for s in steps if s["category"] == "paperwork" and s["rule"] == "paperwork-repeat-read")
    if repeats:
        worst = repeats.most_common(1)[0]
        anomalies.append({"kind": "repeat-read", "ref": str(worst[1]), "detail": worst[0]})
    denied = sum(1 for p in parts if "permission" in error_text(p).lower() and "denied" in error_text(p).lower())
    if denied:
        anomalies.append({"kind": "permission-denied", "ref": str(denied), "detail": "tool errors blocked by permissions"})
    aborted = sum(1 for p in parts if p.get("status") == "error" and "abort" in error_text(p).lower())
    if aborted:
        anomalies.append({"kind": "aborted", "ref": str(aborted), "detail": "aborted tool calls"})
    if counts["unknown"]:
        anomalies.append({"kind": "unknown", "ref": str(counts["unknown"]), "detail": "steps matched no rule"})

    reload_ratio = tokens["cache_read"] / (tokens["cache_read"] + tokens["input"]) if (tokens["cache_read"] + tokens["input"]) else 0.0
    result = {
        "run": root,
        "sessions": ids,
        "directory": root_dir,
        "goal": (meta.get("title") or "")[:200],
        "agents": [meta.get("agent")] if meta.get("agent") else [],
        "targets": targets,
        "declared_by": declared_by,
        "steps": {
            "total": total,
            "target": counts["target"],
            "analysis": counts["analysis"],
            "paperwork": counts["paperwork"],
            "unknown": counts["unknown"],
        },
        "target_share": round(counts["target"] / total, 3) if total else 0.0,
        "paperwork_share": round(counts["paperwork"] / total, 3) if total else 0.0,
        "tokens": tokens,
        "context_reload_ratio": round(reload_ratio, 3),
        "tokens_per_target_step": round(
            (tokens["input"] + tokens["output"] + tokens["cache_read"]) / max(1, counts["target"]), 1
        ),
        "anomalies": anomalies,
    }
    if args.steps:
        result["step_rows"] = steps

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    print(f"run {root}  steps={total}  target={counts['target']} ({result['target_share']:.0%})  "
          f"paperwork={counts['paperwork']}  unknown={counts['unknown']}")
    print(f"tokens input={tokens['input']} cache_read={tokens['cache_read']}  reload_ratio={reload_ratio:.2f}")
    for a in anomalies:
        print(f"  anomaly {a['kind']}: {a['ref']}  {a['detail']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
