# `.feedbacks/runs/`

Um arquivo por run (`<session_id>.json`) + `index.jsonl` append-only. Nada aqui
é versionado; é dado de medição.

## Run file

```json
{
  "run": "ses_...",
  "sessions": ["ses_...", "ses_child..."],
  "directory": "/home/user/proj",
  "goal": "titulo da sessao",
  "targets": ["src/**"],
  "declared_by": "arg|derived",
  "steps": {"total": 120, "target": 48, "analysis": 40, "paperwork": 28, "unknown": 4},
  "target_share": 0.4,
  "paperwork_share": 0.233,
  "tokens": {"input": 0, "output": 0, "cache_read": 0, "cache_write": 0},
  "context_reload_ratio": 0.96,
  "tokens_per_target_step": 12345.6,
  "anomalies": [{"kind": "no-priming", "ref": "48", "detail": "..."}],
  "recorded_at": "2026-12-02T00:00:00+00:00",
  "system_fix": {
    "fix_type": "permission|plugin|skill|command|script|agent-schema|agent-prompt",
    "file": "opencode.json",
    "summary": "o que mudou no sistema",
    "prompt_only": false
  }
}
```

## Regras

- `targets` é declarado pelo executor (`--targets`); sem declaração, deriva dos
  primeiros `edit`/`write` do run e marca `declared_by: "derived"`.
- No máximo **uma** `system_fix` por run, e ela aponta para arquivo do sistema.
- `fix_type: agent-prompt` só passa com `no_mechanical_alternative` e é barrado
  pelo `run_report.py` se o mesmo arquivo de prompt repetir em 5 runs.
- Categorias vêm de `step_rules.json` (versionado), não de julgamento no run.

## Uso

```bash
S=skills/feedback/scripts
python3 $S/step_classify.py --session ses_x                 # leitura
python3 $S/run_report.py --session ses_x --apply            # grava run + index
python3 $S/run_report.py --session ses_x --apply \
  --fix-type permission --fix-file opencode.json \
  --fix-summary "deny edit em .feedbacks/LEARNINGS*"
```
