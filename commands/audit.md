---
description: Fecha o loop de auditoria agora — classifica o run atual, grava o registro e mantém os learnings (reap/prune/lint).
---
Rode a auditoria deste run e reporte em 5 linhas.

Pedido do usuário (pode vir vazio): $ARGUMENTS

```bash
SID="${OPENCODE_SESSION_ID:-}"
python3 ~/.config/opencode/skills/feedback/scripts/audit.py \
  --session "$SID" --home .feedbacks --force
```

Depois:

1. Leia `.feedbacks/runs/<SID>.json` e informe: `steps` por categoria,
   `target_share`, `paperwork_share`, `context_reload_ratio`,
   `tokens_per_target_step` e as anomalias.
2. Se houver anomalia com veredito mecânico (`no-priming`, `permission-denied`,
   `repeat-read`, `unknown`), proponha **uma** correção de sistema (script,
   permissão, cap, schema) — não prosa de agente. Para registrar o run com fix:
   `run_report.py --session "$SID" --home .feedbacks --apply --fix-type <tipo>
   --fix-file <arquivo> --fix-summary "<o que mudou>"`.
3. Se o run produziu um fato candidato (com controle), entregue ao subagente
   `scribe` — não escreva `LEARNINGS.md` à mão.
4. Saída final: números + a anomalia principal + a correção proposta. Sem narração
   do processo.
