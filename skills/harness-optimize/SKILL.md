---
name: harness-optimize
description: Audita e otimiza o próprio harness do OpenCode com evidência — mede custo/contexto, remove duplicação e converte prosa em mecanismo (permissão, cap, script, schema), validando por gates. Use para reduzir custo de contexto, podar skills/agentes, corrigir caps ou consolidar comandos. NÃO use para auditar permissões de um agente (`review-agent-config`) nem para ler atrito de sessão (`feedback`).
---

# Harness optimize — medir, mecanizar, validar

Método para mudar o harness sem "melhorar prompt no escuro". Cada passo tem
entrada mensurável e saída verificável. O que não tem veredito mecânico fica para
o modelo julgar — o resto vira código.

## Quando usar

- "o contexto está caro", "podar skills/agentes", "consolidar comandos";
- um agente estoura steps, ignora regra, ou escreve no que não devia;
- depois de um run longo, para transformar atrito em mudança estrutural.

## Não use

- Permissões de **um** agente contra uso real → `review-agent-config`.
- Atrito de uma **sessão** (o que deu errado) → `feedback`.
- Escrever aprendizado → `scribe` + `learnings`.

## Pré-requisitos

```bash
S=~/.config/opencode/skills/feedback/scripts
python3 -c "import sqlite3,sys; print('ok')"
ls ~/.local/share/opencode/opencode.db   # existe? senão, sem medição
```

## Passo 1 — Baseline (antes de tocar em nada)

```bash
python3 $S/harness_cost.py --json > /tmp/base-cost.json   # always-on em bytes
python3 $S/steps_stats.py --since 180d                    # steps/request por agente
opencode api get /api/agent | python3 -m json.tool | head -40
opencode api get /api/skill  | python3 -m json.tool | head -20
```

Registre três números: `always_on_est_tokens`, `skills` (local + built-in) e o
`p95` de steps do agente em questão. Sem baseline não há como provar ganho.

## Passo 2 — Diagnosticar (sintoma → mecanismo)

| Sintoma medido | Causa provável | Correção mecânica |
|---|---|---|
| skill curta que só encaminha para um comando existente | procedimento duplicado | apagar a skill; conteúdo fica no comando |
| mesmo bloco em N agentes | sem dono único | mover para `AGENTS.md` ou skill; remover N−1 cópias |
| agente com 300 linhas de política e 40 chamadas locais | prosa não governa | `steps:` cap + permissão; cortar prosa |
| `read: ask` em planejador/investigador | fricção sem segurança | `read: allow *` + `deny *.env*` + `allow *.env.example` |
| `edit: allow *` em quem "só lê" | gate ilusório | `edit: deny *` + `allow .plans/**` |
| cap < p95 medido | placeholder do plano | subir para `≈1,2–1,3 × p95` |
| hook/regra que nunca dispara | gatilho inexistente ou location-scoped | usar evento (`session.idle`) ou dar dono único |
| comando de 150 linhas | contrato copiado | extrair skill; comando ≤40 linhas |
| gate que config de projeto pode sobrescrever | regra em `permissions` | mover para `policies` (hard-deny) |

## Passo 3 — Aplicar em fases pequenas

1. Uma mudança = um commit; tag/rollback antes de fase destrutiva
   (`git tag fase-N-pre`, ou backup em `/tmp/opencode/`).
2. Prefira **um** instrumento novo a editar N arquivos à mão.
3. Ao remover skill/comando: `grep -rn "<nome>" --include='*.md'` e corrigir
   referências no mesmo commit.
4. Nunca reescreva conteúdo de domínio (workflow aprovado) só para encolher:
   mova de lugar.

## Passo 4 — Validar (gates, não opinião)

```bash
python3 $S/lint_agents.py            # exit 0
python3 $S/harness_drift.py          # exit 0 (wrapper, similaridade, desc >400)
python3 $S/harness_cost.py           # comparar com /tmp/base-cost.json
opencode api get /api/agent | python3 -c "import json,sys; d={a['id']:a for a in json.load(sys.stdin)['data']}; print({k:(v.get('steps'),len(v['system'])) for k,v in d.items() if k in ('SEU','AGENTES')})"
grep -iE "level=ERROR|invalid permission|unknown action" ~/.local/share/opencode/log/opencode.log | tail -5
```

`/api/agent` mostra a permissão **efetiva** (última regra que casa vence) — valide
o resultado, não o arquivo. Não peça restart: o watcher recarrega.

## Passo 5 — Registrar (para a próxima correção ser mais barata)

```bash
python3 $S/run_report.py --session "$OPENCODE_SESSION_ID" --home .feedbacks --apply \
  --fix-type <permission|plugin|skill|command|script|agent-schema> \
  --fix-file <arquivo> --fix-summary "<o que mudou no sistema>"
```

- `fix-type=agent-prompt` só com `--no-mechanical-alternative` e nunca repetido no
  mesmo arquivo em 5 runs.
- Fato durável (com run + controle + morte) → subagente `scribe`.
- O plugin `harness-audit` já grava o run e roda `reap/prune/lint` 1×/dia; você só
  adiciona o `system_fix`.

## Passo 6 — Provar o ganho

| Métrica | Como medir | Alvo típico |
|---|---|---|
| Custo always-on | `harness_cost.py` | −25% ou mais no alvo |
| Steps por request | `steps_stats.py` | p95 cai ou cap ≥ p95 |
| Duplicação | `harness_drift.py` | 0 issues |
| Gate furado | `/api/agent` | permissão efetiva como desenhada |
| Execução real | `audit.py` / `.feedbacks/runs/` | run gravado sem intervenção |

Se o número não caiu, a mudança não valeu — reverta em vez de defender.

## Anti-padrões

- Editar prosa de agente quando o problema é schema/contagem/permissão.
- Cap de `steps` escolhido por intuição (foi assim que um cap 25 truncou 50% dos planos).
- Contar tool calls como steps (chamada paralela = 1 step; meça mensagens de assistant).
- Confiar em hook `prompt` para gatilho global (é location-scoped; evento é server-wide).
- Deletar conteúdo de domínio para "reduzir bytes".
- Fechar fase com `lint_agents`/`harness_drift` vermelho.

## Checklist de saída

- [ ] baseline + número final medidos
- [ ] `lint_agents` e `harness_drift` exit 0
- [ ] `/api/agent` confirma caps e permissões efetivas
- [ ] referências a arquivos removidos = 0
- [ ] um commit por fase (ou tag de rollback)
- [ ] run registrado com `system_fix` mecânico
- [ ] o que ficou pendente está escrito, com o motivo (amostra insuficiente, decisão de produto…)
