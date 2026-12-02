---
description: Gera feedback acionável (local ou global) a partir das sessões do OpenCode, com estado incremental e contagem de steps em `.feedbacks/`.
---
Use a skill `feedback` para esta tarefa.

Pedido do usuário (pode vir vazio): $ARGUMENTS

Procedimento:
1. Carregue a skill `feedback` e siga a detecção de escopo (local × global);
   faça no máximo uma `question` por execução.
2. Rode os scripts em `~/.config/opencode/skills/feedback/scripts/` com
   `python3` (stdlib). Nunca leia transcrição inteira: trabalhe sobre o digest.
3. Classifique os steps do run (código, não opinião) e grave o run:

   ```bash
   python3 "$FB/step_classify.py" --session "$SID"
   python3 "$FB/run_report.py" --session "$SID" --apply --fix-type <tipo> \
     --fix-file <arquivo> --fix-summary "<mudança de sistema>"
   ```

   Uma única `system_fix` por run, sempre em arquivo do sistema. `agent-prompt`
   só com `--no-mechanical-alternative`.
4. Entregue o relatório em `.feedbacks/local/<session-id>.md` ou
   `.feedbacks/global/<YYYY-MM-DD-HHmm>.md`, citando `target_share`,
   `tokens_per_target_step` e as anomalias do run.
5. Aprendizado durável não é escrito aqui: produza candidatos (claim +
   evidência) e entregue ao subagente `scribe`, que grava via `learnings.py`.
6. Não aplique mudanças sozinho: proponha ações com arquivo + trecho +
   `sessão + seq` e peça confirmação.
