---
description: Fecha o loop de auditoria agora — classifica o run atual, grava o registro e mantém os learnings (reap/prune/lint).
agent: orchestrator
---

Feche o loop de auditoria deste run. **Não** rode `audit.py`, shell, `read`,
`glob` nem `grep` inline: quem executa é o subagente `audit`.

Pedido do usuário (pode vir vazio): $ARGUMENTS

Despache **um** `subagent` com `agent: audit` e passe, no prompt:

- `session=$OPENCODE_SESSION_ID` (se o valor estiver vazio, passe
  `session=auto`; nunca passe string vazia);
- `directory=<diretório do projeto atual>`;
- `pedido=$ARGUMENTS`.

O subagente resolve a sessão para a **raiz** (via `OPENCODE_SESSION_ID` quando
`auto`), roda `audit.py --session auto --home .feedbacks --force`, lê
`.feedbacks/runs/<root>.json` e devolve as 5 linhas: steps por categoria,
`target_share`/`paperwork_share`, `context_reload_ratio`/
`tokens_per_target_step`, anomalias e a anomalia principal.

Ao receber o retorno:

1. Devolva as 5 linhas ao usuário, sem narração do processo.
2. Se o subagente propuser um `system_fix` mecânico, ele já foi registrado com
   `run_report.py --apply`; não reaplique.
3. Se houver um candidato de learning (`claim`, `run`, `control`, `kill`),
   entregue ao subagente `scribe` — não escreva `LEARNINGS.md` à mão.
