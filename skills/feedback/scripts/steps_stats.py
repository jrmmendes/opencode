#!/usr/bin/env python3
"""Step distribution per agent, measured per request (not per session).

`steps` caps the agent loop of a single request, so the unit that matters is
"tool calls between two user prompts". Sessions overestimate it; this script
splits each session at its user messages.

    python3 steps_stats.py [--since 180d] [--json] [--min-requests 10]

Output per agent: sessions, requests, p50, p90, p95, max and a suggested cap
(ceil(p95) rounded up to 5, floored at 20). Agents with too few requests get
`suggested: null` — a cap without sample is a guess.
"""

from __future__ import annotations

import argparse
import json
import math
import statistics
import sys
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import session_core as sc  # noqa: E402


def pct(values, q):
    if not values:
        return 0
    ordered = sorted(values)
    idx = max(0, min(len(ordered) - 1, math.ceil(q * len(ordered)) - 1))
    return ordered[idx]


def requests_of(con, sid):
    """Steps and tool calls per request, split at user messages.

    A V2 step is an assistant message (one model turn); parallel tool calls in
    the same turn count once. Tool calls are reported alongside as context.
    """
    rows = [r for r in sc.timeline(con, [sid], prefer_v2=True) if r["type"] in {"user", "assistant"}]
    cuts = [r["seq"] for r in rows if r["type"] == "user"]
    if not cuts:
        return []
    index_of = lambda seq: max(i for i, cut in enumerate(cuts) if seq >= cut) if any(seq >= c for c in cuts) else 0
    steps, tools = Counter(), Counter()
    for row in rows:
        slot = index_of(row["seq"] or 0)
        if row["type"] == "assistant":
            steps[slot] += 1
    for part in sc.load_tool_parts(con, [sid], prefer_v2=True):
        tools[index_of(part.get("seq") or 0)] += 1
    slots = [s for s in steps if steps[s]]
    return [(steps[s], tools[s]) for s in slots]


def main(argv=None):
    ap = argparse.ArgumentParser(description="Step distribution per agent (per request).")
    ap.add_argument("--db", default=sc.DEFAULT_DB)
    ap.add_argument("--since", default="180d")
    ap.add_argument("--min-requests", type=int, default=10)
    ap.add_argument("--agent")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)

    days = int("".join(ch for ch in args.since if ch.isdigit()) or 180)
    cutoff = int((datetime.now(timezone.utc) - timedelta(days=days)).timestamp() * 1000)

    con = sc.connect(args.db)
    sc.ensure_supported(con)
    rows = con.execute(
        "select id, agent from session_v2 where agent is not null and time_created > ? order by time_created",
        (cutoff,),
    ).fetchall()
    if args.agent:
        rows = [r for r in rows if r[1] == args.agent]

    per_agent = defaultdict(lambda: {"sessions": 0, "steps": [], "tools": []})
    for sid, agent in rows:
        try:
            counts = requests_of(con, sid)
        except Exception:
            continue
        if not counts:
            continue
        per_agent[agent]["sessions"] += 1
        per_agent[agent]["steps"].extend(s for s, _ in counts)
        per_agent[agent]["tools"].extend(t for _, t in counts)

    out = []
    for agent, data in sorted(per_agent.items(), key=lambda kv: -len(kv[1]["steps"])):
        steps = data["steps"]
        n = len(steps)
        p95 = pct(steps, 0.95)
        suggested = None
        if n >= args.min_requests:
            suggested = max(20, int(math.ceil(p95 / 5.0) * 5))
        out.append(
            {
                "agent": agent,
                "sessions": data["sessions"],
                "requests": n,
                "p50": pct(steps, 0.50),
                "p90": pct(steps, 0.90),
                "p95": p95,
                "max": max(steps),
                "tools_p95": pct(data["tools"], 0.95),
                "suggested_steps": suggested,
            }
        )

    if args.json:
        print(json.dumps(out, ensure_ascii=False, indent=2))
        return 0

    print(f"{'agente':<16}{'sess':>6}{'req':>6}{'p50':>6}{'p90':>6}{'p95':>6}{'max':>6}{'tools95':>8}{'cap?':>7}")
    for r in out:
        cap = r["suggested_steps"] if r["suggested_steps"] else "-"
        print(
            f"{r['agent']:<16}{r['sessions']:>6}{r['requests']:>6}{r['p50']:>6}"
            f"{r['p90']:>6}{r['p95']:>6}{r['max']:>6}{r['tools_p95']:>8}{str(cap):>7}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
