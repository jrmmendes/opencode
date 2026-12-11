#!/usr/bin/env python3
"""Close the audit loop without asking an agent to remember.

Called by the `harness-audit` plugin on every new prompt (fire-and-forget) and
by the `/audit` command on demand.

For one session tree it:
  1. resolves the *root* session (`auto` -> OPENCODE_SESSION_ID -> `root_of`);
  2. skips if there are no new steps since the last audit (state keyed by root);
  3. classifies the run and appends `.feedbacks/runs/<root>.json` + index;
  4. once per day, runs `reap` -> `prune` -> `lint` over the learnings.

It never fails the caller: every error is logged to `<home>/audit.log` and the
exit code stays 0 (except for usage errors). An empty session is skipped, never
recorded as `""`.

    python3 audit.py [--session auto|ses_x] [--home .feedbacks] [--quiet] [--force]
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import session_core as sc  # noqa: E402

LOG_MAX = 200_000


def log(home: Path, msg: str):
    try:
        home.mkdir(parents=True, exist_ok=True)
        path = home / "audit.log"
        if path.exists() and path.stat().st_size > LOG_MAX:
            path.write_text("", encoding="utf-8")
        with path.open("a", encoding="utf-8") as fh:
            fh.write(f"{date.today().isoformat()} {msg}\n")
    except OSError:
        pass


def load_state(home: Path):
    path = home / "audit.state.json"
    try:
        state = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {"sessions": {}, "daily": None}
    if not isinstance(state.get("sessions"), dict):
        state["sessions"] = {}
    return state


def save_state(home: Path, state):
    try:
        home.mkdir(parents=True, exist_ok=True)
        (home / "audit.state.json").write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
    except OSError as exc:
        log(home, f"state write failed: {exc}")


def last_seq(con, session_ids):
    best = 0
    marks = ",".join("?" * len(session_ids))
    try:
        row = con.execute(
            f"select max(seq) from session_message where session_id in ({marks})", session_ids
        ).fetchone()
        best = int(row[0] or 0)
    except Exception:
        pass
    return best


def run(cmd, home: Path):
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        if out.returncode != 0:
            log(home, f"{' '.join(map(str, cmd[:3]))} exit={out.returncode}: {out.stderr.strip()[:300]}")
        return out
    except Exception as exc:
        log(home, f"{' '.join(map(str, cmd[:3]))} failed: {exc}")
        return None


def main(argv=None):
    ap = argparse.ArgumentParser(description="Audit a run and maintain learnings.")
    ap.add_argument(
        "--session",
        default="auto",
        help="root/child session id, or 'auto' (default) to use OPENCODE_SESSION_ID",
    )
    ap.add_argument("--home", default=".feedbacks")
    ap.add_argument("--db", default=sc.DEFAULT_DB)
    ap.add_argument("--quiet", action="store_true")
    ap.add_argument("--force", action="store_true", help="ignore the last_seq cursor")
    ap.add_argument("--no-daily", action="store_true")
    args = ap.parse_args(argv)

    home = Path(args.home).expanduser()
    try:
        con = sc.connect(args.db)
        sc.ensure_supported(con)
        root = sc.resolve_root(con, args.session)
        if not root:
            log(home, f"no session (--session={args.session!r}, OPENCODE_SESSION_ID empty); skipped")
            if not args.quiet:
                print("audit: no session (pass --session <id> or set OPENCODE_SESSION_ID)")
            return 0
        ids = sc.session_tree(con, root)
        seq = last_seq(con, ids)
    except Exception as exc:
        log(home, f"db unavailable: {exc}")
        return 0

    state = load_state(home)
    if "" in state["sessions"]:
        save_state(home, state)
    seen = state["sessions"].get(root)
    if seen is not None and seq <= int(seen) and not args.force:
        if not args.quiet:
            print(f"audit: no new steps ({seq})")
        return 0

    # 1) run record (one system_fix stays empty: the agent owns that judgement)
    report = run(
        [sys.executable, str(HERE / "run_report.py"), "--session", root, "--home", str(home), "--apply"],
        home,
    )
    if report is None:
        return 0

    state["sessions"][root] = seq

    # 2) learnings maintenance, at most once a day
    today = date.today().isoformat()
    if not args.no_daily and state.get("daily") != today:
        learn = Path.home() / ".config/opencode/skills/learnings/scripts/learnings.py"
        if learn.exists():
            for cmd in (["reap", "--apply"], ["prune", "--max-live", "40", "--apply"], ["lint"]):
                run([sys.executable, str(learn), *cmd, "--home", str(home)], home)
        state["daily"] = today

    save_state(home, state)
    if not args.quiet:
        print(report.stdout.strip().splitlines()[0] if report.stdout.strip() else "audit: recorded")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
