#!/usr/bin/env python3
"""Turn a classified run into .feedbacks/runs/<id>.json plus an index line.

One system_fix per run, and prompt-only fixes are rejected unless the run
justifies why no mechanical alternative exists. That is what stops the
"edit the prompt until it passes" loop.

    python3 run_report.py --session ses_x --apply
    python3 run_report.py --session ses_x --apply \
        --fix-type permission --fix-file opencode.json \
        --fix-summary "deny edit on .feedbacks/LEARNINGS*"
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
MECHANICAL = {"permission", "plugin", "skill", "command", "script", "agent-schema"}


def classify(session, targets, rules):
    cmd = [sys.executable, str(HERE / "step_classify.py"), "--session", session, "--json"]
    if rules:
        cmd += ["--rules", rules]
    if targets:
        cmd += ["--targets", *targets]
    out = subprocess.run(cmd, capture_output=True, text=True)
    if out.returncode != 0:
        raise SystemExit(f"step_classify failed: {out.stderr.strip()}")
    return json.loads(out.stdout)


def prompt_repeat_guard(index_path, fix_file, window=5):
    """True when fix_file already appeared as a prompt-only fix in the last window runs."""
    if not index_path.exists():
        return False
    rows = [json.loads(line) for line in index_path.read_text().splitlines() if line.strip()]
    hits = [
        r
        for r in rows[-window:]
        if (r.get("system_fix") or {}).get("file") == fix_file and (r.get("system_fix") or {}).get("prompt_only")
    ]
    return bool(hits)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Write a run record.")
    ap.add_argument("--session", required=True)
    ap.add_argument("--home", default=".feedbacks")
    ap.add_argument("--targets", nargs="*")
    ap.add_argument("--rules")
    ap.add_argument("--fix-type", choices=sorted(MECHANICAL | {"agent-prompt"}))
    ap.add_argument("--fix-file")
    ap.add_argument("--fix-summary")
    ap.add_argument("--no-mechanical-alternative")
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args(argv)

    data = classify(args.session, args.targets, args.rules)
    fix = None
    if args.fix_type:
        if not args.fix_file or not args.fix_summary:
            raise SystemExit("--fix-type exige --fix-file e --fix-summary")
        prompt_only = args.fix_type == "agent-prompt"
        if prompt_only and not args.no_mechanical_alternative:
            raise SystemExit(
                "fix agent-prompt rejeitado: descreva por que nao ha alternativa mecanica "
                "(--no-mechanical-alternative) ou use uma correcao de sistema"
            )
        fix = {
            "fix_type": args.fix_type,
            "file": args.fix_file,
            "summary": args.fix_summary,
            "prompt_only": prompt_only,
            **({"no_mechanical_alternative": args.no_mechanical_alternative} if prompt_only else {}),
        }
        index_path = Path(args.home).expanduser() / "runs" / "index.jsonl"
        if prompt_only and prompt_repeat_guard(index_path, args.fix_file):
            raise SystemExit(f"fix prompt-only repetido para {args.fix_file} em 5 runs; corrija o mecanismo")
    try:
        cost = subprocess.run(
            [sys.executable, str(HERE / "harness_cost.py"), "--config", str(Path("~/.config/opencode").expanduser()), "--json"],
            capture_output=True, text=True, timeout=30,
        )
        if cost.returncode == 0:
            data["harness"] = json.loads(cost.stdout)["totals"]
    except Exception:
        pass
    data["system_fix"] = fix
    data["recorded_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")

    if not args.apply:
        print(json.dumps(data, ensure_ascii=False, indent=2))
        return 0

    home = Path(args.home).expanduser()
    runs = home / "runs"
    runs.mkdir(parents=True, exist_ok=True)
    path = runs / f"{args.session}.json"
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    row = {k: data[k] for k in (
        "run", "recorded_at", "goal", "targets", "declared_by",
        "steps", "target_share", "paperwork_share", "tokens",
        "context_reload_ratio", "tokens_per_target_step", "anomalies", "harness", "system_fix",
    )}
    index = runs / "index.jsonl"
    keep = []
    if index.exists():
        keep = [ln for ln in index.read_text().splitlines()
                if ln.strip() and json.loads(ln).get("run") != row["run"]]
    keep.append(json.dumps(row, ensure_ascii=False))
    index.write_text("\n".join(keep) + "\n", encoding="utf-8")
    print(f"wrote {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
