#!/usr/bin/env python3
"""Evidence-gated learnings for the harness.

A line is admitted only with a saved run, a working control and a death
condition. Everything that has a mechanical verdict lives here, not in a prompt.

    learnings.py add    --home .feedbacks --scope global --kind workflow \
                        --claim "..." --run ses_x@38 --report .feedbacks/g.md \
                        --control "..." --kill "ko_when target_share>=0.6 for 2runs"
    learnings.py lint   --home .feedbacks
    learnings.py reap   --home .feedbacks [--apply]
    learnings.py prune  --home .feedbacks --max-live 40 [--apply]
    learnings.py brief  --home .feedbacks [--kind workflow] [--max 10]

Exit: 0 ok | 2 schema | 3 evidence not found | 4 budget | 5 lock
"""

from __future__ import annotations

import argparse
import fcntl
import json
import re
import sqlite3
import sys
from datetime import date
from pathlib import Path

KINDS = {"context", "instruction", "workflow", "failure", "permission", "cost"}
SCOPES = {"global": "g", "repo": "r"}
METRICS = {
    "target_share", "paperwork_share", "context_reload_ratio",
    "tokens_per_target_step", "steps", "steps_target", "steps_paperwork",
    "wrapper_skills", "steps_without_cap", "autoinvoke_skills", "dup_blocks",
    "always_on_est_tokens",
}
HARNESS_METRICS = {"wrapper_skills", "steps_without_cap", "autoinvoke_skills", "dup_blocks", "always_on_est_tokens"}
OPS = {">=": lambda a, b: a >= b, "<=": lambda a, b: a <= b, ">": lambda a, b: a > b, "<": lambda a, b: a < b, "==": lambda a, b: a == b}
RUN_RE = re.compile(r"^(ses_[A-Za-z0-9]+)@(\d+)$")
KILL_RE = re.compile(r"^ko_when\s+(\w+)\s*(>=|<=|>|<|==)\s*([0-9.]+)\s+for\s+(\d+)runs?$")
TTL_RE = re.compile(r"^ttl:(\d+)runs?$")
SIGNAL_RE = re.compile(r"^signal:[a-z]+:.+$")
LINE_RE = re.compile(r"^- (L-[gr]-\d{4}) \| (.+)$")
MAX_ADD_PER_RUN = 5
MAX_LIVE = 40
DB = "~/.local/share/opencode/opencode.db"
HOME_PREFIX = str(Path.home())


def normalize_home(text):
    """Normaliza o prefixo do home para `~` (convenção do repo)."""
    return text.replace(HOME_PREFIX, "~")


class Fail(Exception):
    def __init__(self, code, msg):
        self.code = code
        super().__init__(msg)


def paths(home):
    home = Path(home).expanduser()
    return home, home / "LEARNINGS.md", home / "LEARNINGS.archive.md", home / "runs" / "index.jsonl"


def parse_line(raw):
    m = LINE_RE.match(raw.strip())
    if not m:
        raise Fail(2, f"linha fora de formato: {raw[:60]}")
    lid, rest = m.group(1), m.group(2)
    parts = [p.strip() for p in rest.split(" | ")]
    if len(parts) != 8:
        raise Fail(2, f"{lid}: esperado 8 campos, achei {len(parts)}")
    keys = ("date", "scope", "kind", "claim", "run", "control", "kill", "hits")
    row = dict(zip(keys, parts))
    row["id"] = lid
    row["raw"] = raw
    return row


def check_row(row, home_scope):
    lid = row["id"]
    if row["scope"] not in SCOPES:
        raise Fail(2, f"{lid}: scope inválido {row['scope']!r}")
    if row["scope"] != home_scope:
        raise Fail(2, f"{lid}: scope {row['scope']} != arquivo {home_scope}")
    if not re.match(r"^\d{4}-\d{2}-\d{2}$", row["date"]):
        raise Fail(2, f"{lid}: date inválida")
    if row["kind"] not in KINDS:
        raise Fail(2, f"{lid}: kind inválido {row['kind']!r}")
    if not row["claim"] or len(row["claim"]) > 160:
        raise Fail(2, f"{lid}: claim vazia ou >160 chars")
    run = row["run"]
    if not run.startswith("run=") or not RUN_RE.match(run[4:].split(" ")[0]):
        raise Fail(2, f"{lid}: run deve ser run=<ses>@<seq>")
    if "report=" not in run:
        raise Fail(2, f"{lid}: run sem report=")
    if not row["control"].startswith("control=") or len(row["control"]) < 20:
        raise Fail(2, f"{lid}: control ausente/curto (o que funcionou?)")
    kill = row["kill"]
    if not kill.startswith("kill=") or not kill_ok(kill[5:]):
        raise Fail(2, f"{lid}: kill inválido {kill!r}")
    if "|" in row["claim"] or "|" in row["control"]:
        raise Fail(2, f"{lid}: '|' não é permitido em claim/control")


def kill_ok(text):
    text = text.strip()
    m = KILL_RE.match(text)
    if m and m.group(1) in METRICS:
        return True
    return bool(TTL_RE.match(text) or SIGNAL_RE.match(text))


def render(row):
    return " | ".join(
        [
            f"- {row['id']}", row["date"], row["scope"], row["kind"], row["claim"],
            row["run"], row["control"], row["kill"], str(row["hits"]),
        ]
    )


def read_all(path, scope):
    if not path.exists():
        return []
    rows = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        if not raw.strip().startswith("- L-"):
            continue
        row = parse_line(raw)
        check_row(row, scope)
        rows.append(row)
    return rows


def next_id(rows, scope):
    prefix = f"L-{SCOPES[scope]}-"
    used = [int(r["id"].rsplit("-", 1)[1]) for r in rows if r["id"].startswith(prefix)]
    return f"{prefix}{(max(used) + 1) if used else 1:04d}"


def evidence_ok(run_ref, db=DB):
    m = RUN_RE.match(run_ref)
    if not m:
        return False, "run fora de formato"
    sid, seq = m.group(1), int(m.group(2))
    path = Path(db).expanduser()
    if not path.exists():
        return True, "DB ausente: evidência não verificada"
    con = sqlite3.connect(f"file:{path}?mode=ro", uri=True, timeout=10)
    try:
        last = None
        for table in ("session_message",):
            try:
                last = con.execute(f"select max(seq) from {table} where session_id=?", (sid,)).fetchone()[0]
            except sqlite3.DatabaseError:
                last = None
        if last is None:
            try:
                row = con.execute("select 1 from session where id=?", (sid,)).fetchone()
                return (True, "V1: seq não aplicável") if row else (False, f"sessão {sid} não existe")
            except sqlite3.DatabaseError:
                return False, f"sessão {sid} não existe"
        if seq > int(last):
            return False, f"seq {seq} > último seq {last} de {sid}"
        return True, "ok"
    finally:
        con.close()


def lock(home):
    home.mkdir(parents=True, exist_ok=True)
    fh = open(home / ".learnings.lock", "w")
    try:
        fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        raise Fail(5, "lock ocupado (.learnings.lock)")
    return fh


def cmd_add(args):
    home, live_path, _, _ = paths(args.home)
    fh = lock(home)
    try:
        rows = read_all(live_path, args.scope)
        run_ref = args.run
        if evidence_ok(run_ref)[0] is False:
            raise Fail(3, f"evidência não encontrada: {evidence_ok(run_ref)[1]}")
        same_run = [r for r in rows if r["run"].split(" ")[0] == f"run={run_ref}"]
        if len(same_run) >= MAX_ADD_PER_RUN:
            raise Fail(4, f"orçamento: {MAX_ADD_PER_RUN} add por run já usados")
        if len(rows) >= MAX_LIVE:
            raise Fail(4, f"orçamento: {MAX_LIVE} linhas vivas; rode prune")

        row = {
            "id": next_id(rows, args.scope),
            "date": args.date or date.today().isoformat(),
            "scope": args.scope,
            "kind": args.kind,
            "claim": normalize_home(" ".join(args.claim.split())),
            "run": f"run={run_ref} report={normalize_home(args.report)}",
            "control": f"control={normalize_home(args.control)}",
            "kill": f"kill={args.kill}",
            "hits": 0,
        }
        check_row(row, args.scope)
        line = render(row)
        if args.dry_run:
            print(line)
            return 0
        if not live_path.exists():
            live_path.write_text("# LEARNINGS — fatos admitidos só com run + controle + kill\n\n", encoding="utf-8")
        with live_path.open("a", encoding="utf-8") as out:
            out.write(line + "\n")
        print(f"{row['id']} gravado: {row['claim'][:80]}")
        return 0
    finally:
        fh.close()


def cmd_lint(args):
    home, live_path, arch_path, _ = paths(args.home)
    problems = []
    total = 0
    for path, scope in ((live_path, args.scope), (arch_path, args.scope)):
        if not path.exists():
            continue
        ids = set()
        for raw in path.read_text(encoding="utf-8").splitlines():
            if not raw.strip().startswith("- L-"):
                continue
            total += 1
            try:
                row = parse_line(raw)
                check_row(row, scope)
                if row["id"] in ids:
                    problems.append(f"{row['id']}: id duplicado em {path.name}")
                ids.add(row["id"])
            except Fail as exc:
                problems.append(str(exc))
    print(f"linhas={total} problemas={len(problems)}")
    for p in problems:
        print(f"  - {p}")
    return 1 if problems else 0


def load_index(home):
    _, _, _, index = paths(home)
    if not index.exists():
        return []
    return [json.loads(line) for line in index.read_text().splitlines() if line.strip()]


def value_of(row, metric):
    steps = row.get("steps") or {}
    mapping = {
        "target_share": row.get("target_share"),
        "paperwork_share": row.get("paperwork_share"),
        "context_reload_ratio": row.get("context_reload_ratio"),
        "tokens_per_target_step": row.get("tokens_per_target_step"),
        "steps": steps.get("total"),
        "steps_target": steps.get("target"),
        "steps_paperwork": steps.get("paperwork"),
    }
    val = mapping.get(metric)
    if val is None and metric in HARNESS_METRICS:
        val = (row.get("harness") or {}).get(metric)
    return None if val is None else float(val)


def cmd_reap(args):
    home, live_path, arch_path, _ = paths(args.home)
    fh = lock(home)
    try:
        rows = read_all(live_path, args.scope)
        index = load_index(home)
        keep, dead = [], []
        for row in rows:
            kill = row["kill"][5:].strip()
            why = None
            m = KILL_RE.match(kill)
            if m:
                metric, op, val, n = m.group(1), m.group(2), float(m.group(3)), int(m.group(4))
                series = [value_of(r, metric) for r in index[-n:]]
                if len(series) == n and all(v is not None for v in series) and all(OPS[op](v, val) for v in series):
                    why = f"{metric} {op} {val} em {n} runs"
            else:
                t = TTL_RE.match(kill)
                if t:
                    run_id = RUN_RE.match(row["run"][4:].split(" ")[0])
                    if run_id and index:
                        pos = next((i for i, r in enumerate(index) if r.get("run") == run_id.group(1)), None)
                        if pos is not None and len(index) - pos - 1 >= int(t.group(1)):
                            why = f"ttl {t.group(1)} runs"
            (dead if why else keep).append((row, why))

        print(f"vivas={len(keep)} mortas={len(dead)}")
        for row, why in dead:
            print(f"  morre {row['id']}: {why}")
        if not args.apply or not dead:
            return 0

        live_path.write_text(
            "# LEARNINGS — fatos admitidos só com run + controle + kill\n\n" + "\n".join(render(r) for r, _ in keep) + "\n",
            encoding="utf-8",
        )
        if not arch_path.exists():
            arch_path.write_text("# LEARNINGS (archive) — fatos mortos, nunca apagados\n\n", encoding="utf-8")
        with arch_path.open("a", encoding="utf-8") as out:
            for row, why in dead:
                out.write(f"{render(row)} | died_at={date.today().isoformat()} | died_why={why}\n")
        return 0
    finally:
        fh.close()


def cmd_prune(args):
    home, live_path, arch_path, _ = paths(args.home)
    fh = lock(home)
    try:
        rows = read_all(live_path, args.scope)
        if len(rows) <= args.max_live:
            print(f"vivas={len(rows)} <= {args.max_live}: nada a podar")
            return 0
        rows_sorted = sorted(rows, key=lambda r: (int(r["hits"]), r["id"]))
        drop = rows_sorted[: len(rows) - args.max_live]
        print(f"podar {len(drop)}: " + ", ".join(r["id"] for r in drop))
        if not args.apply:
            return 0
        drop_ids = {r["id"] for r in drop}
        keep = [r for r in rows if r["id"] not in drop_ids]
        live_path.write_text("# LEARNINGS — fatos admitidos só com run + controle + kill\n\n" + "\n".join(render(r) for r in keep) + "\n", encoding="utf-8")
        if not arch_path.exists():
            arch_path.write_text("# LEARNINGS (archive) — fatos mortos, nunca apagados\n\n", encoding="utf-8")
        with arch_path.open("a", encoding="utf-8") as out:
            for row in drop:
                out.write(f"{render(row)} | died_at={date.today().isoformat()} | died_why=prune\n")
        return 0
    finally:
        fh.close()


def cmd_normalize(args):
    home, live_path, _, _ = paths(args.home)
    fh = lock(home)
    try:
        rows = read_all(live_path, args.scope)
        out, changed = [], 0
        for raw in live_path.read_text(encoding="utf-8").splitlines():
            if not raw.strip().startswith("- L-"):
                out.append(raw)
                continue
            row = parse_line(raw)
            new_line = render(row)
            for key in ("claim", "run", "control", "kill"):
                norm = normalize_home(row[key])
                if norm != row[key]:
                    row[key] = norm
                    new_line = render(row)
            check_row(row, args.scope)
            if new_line != raw:
                changed += 1
            out.append(new_line)
        print(f"linhas={len(rows)} alteradas={changed}")
        if args.apply and changed:
            live_path.write_text("\n".join(out) + "\n", encoding="utf-8")
        return 0
    finally:
        fh.close()


def cmd_brief(args):
    _, live_path, _, _ = paths(args.home)
    rows = read_all(live_path, args.scope)
    if args.kind:
        rows = [r for r in rows if r["kind"] == args.kind]
    rows = rows[: args.max]
    for row in rows:
        print(f"[{row['id']}] {row['claim']}  ({row['kill'][5:]})")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description="Evidence-gated learnings.")
    sub = ap.add_subparsers(dest="cmd", required=True)

    add = sub.add_parser("add")
    add.add_argument("--home", default=".feedbacks")
    add.add_argument("--scope", choices=sorted(SCOPES), default="global")
    add.add_argument("--kind", choices=sorted(KINDS), required=True)
    add.add_argument("--claim", required=True)
    add.add_argument("--run", required=True, help="ses_x@seq")
    add.add_argument("--report", required=True)
    add.add_argument("--control", required=True)
    add.add_argument("--kill", required=True)
    add.add_argument("--date")
    add.add_argument("--dry-run", action="store_true")

    lint = sub.add_parser("lint")
    lint.add_argument("--home", default=".feedbacks")
    lint.add_argument("--scope", choices=sorted(SCOPES), default="global")

    reap = sub.add_parser("reap")
    reap.add_argument("--home", default=".feedbacks")
    reap.add_argument("--scope", choices=sorted(SCOPES), default="global")
    reap.add_argument("--apply", action="store_true")

    prune = sub.add_parser("prune")
    prune.add_argument("--home", default=".feedbacks")
    prune.add_argument("--scope", choices=sorted(SCOPES), default="global")
    prune.add_argument("--max-live", type=int, default=MAX_LIVE)
    prune.add_argument("--apply", action="store_true")

    normalize = sub.add_parser("normalize")
    normalize.add_argument("--home", default=".feedbacks")
    normalize.add_argument("--scope", choices=sorted(SCOPES), default="global")
    normalize.add_argument("--apply", action="store_true")

    brief = sub.add_parser("brief")
    brief.add_argument("--home", default=".feedbacks")
    brief.add_argument("--scope", choices=sorted(SCOPES), default="global")
    brief.add_argument("--kind", choices=sorted(KINDS))
    brief.add_argument("--max", type=int, default=10)

    args = ap.parse_args(argv)
    try:
        return {
            "add": cmd_add, "lint": cmd_lint, "reap": cmd_reap, "prune": cmd_prune,
            "normalize": cmd_normalize, "brief": cmd_brief,
        }[args.cmd](args)
    except Fail as exc:
        print(f"erro[{exc.code}]: {exc}", file=sys.stderr)
        return exc.code


if __name__ == "__main__":
    raise SystemExit(main())
