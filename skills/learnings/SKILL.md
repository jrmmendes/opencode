---
name: learnings
description: Registra, valida, poda e consulta aprendizado durável do harness em `.feedbacks/LEARNINGS.md` com gate de evidência. Use quando um run terminou e há um fato candidato (o que funcionou, o que falhou), quando pedirem "o que aprendemos", ou para revalidar fatos antigos. Cada linha exige run salvo, controle que funcionou e condição de morte; escrita só via `learnings.py`.
---

# Learnings — memória com gate

Um agente só aprende a partir de evidência. Este arquivo é a única memória
durável do harness, e ele é **barato por construção**: não é auto-carregado em
prompt, só é lido sob demanda (`brief`) pelo `harness`, `feedback` ou `scribe`.

## Regra de ouro

Uma linha entra se, e só se, tiver:

1. `run=<ses>@<seq>` de um run que existe no banco.
2. `control=` — o que **funcionou** no run de contraste (≥20 chars).
3. `kill=` — quando o fato deixa de valer.

Sem os três, é opinião. O script recusa (exit 2/3) e não há como contornar por
prompt: `edit` em `LEARNINGS*.md` é negado globalmente.

## Formato da linha

```
- L-g-0007 | 2026-12-02 | global | workflow | despachar `explore` antes do 1º `read` quando o alvo tem <5 arquivos | run=ses_x@38 report=.feedbacks/global/2026-12-02-1010.md | control=ses_y: explore-first, 0 re-read | kill=ko_when target_share>=0.6 for 2runs | hits=0
```

| Campo | Regra |
| --- | --- |
| `id` | `L-g-NNNN` (global) / `L-r-NNNN` (repo), sequencial e imutável |
| `date` | `YYYY-MM-DD` |
| `scope` | `global` \| `repo`, igual ao arquivo |
| `kind` | `context` \| `instruction` \| `workflow` \| `failure` \| `permission` \| `cost` |
| `claim` | imperativa, acionável, ≤160 chars, sem `|` |
| `run` | `run=<ses>@<seq> report=<path>` |
| `control` | `control=<o que funcionou>`, ≥20 chars |
| `kill` | `ko_when <métrica> <op> <valor> for <n>runs`, `ttl:<n>runs` ou `signal:<kind>:<ref>` |
| `hits` | quantas vezes foi citada depois |

Métricas aceitas no `kill`: `target_share`, `paperwork_share`,
`context_reload_ratio`, `tokens_per_target_step`, `steps`, `steps_target`,
`steps_paperwork`. Detalhes em `references/schema.md`.

## Fluxo de um run

1. O executor termina e roda `feedback`/`run_report.py` (o run vira
   `.feedbacks/runs/<id>.json`).
2. Ele redige até 5 candidatos: `claim` + evidência (run/seq) + controle.
3. Despacha o subagente `scribe` com o digest e os candidatos.
4. `scribe` roda `learnings.py add` — o gate decide, não o modelo.
5. `harness` roda, ao final da fase/run: `reap --apply` → `prune --apply` →
   `lint`. Falha no lint = run incompleto.

## Comandos

```bash
L=~/.config/opencode/skills/learnings/scripts/learnings.py
python3 $L add --home .feedbacks --scope global --kind workflow \
  --claim "..." --run ses_x@38 --report .feedbacks/global/x.md \
  --control "..." --kill "ko_when target_share>=0.6 for 2runs"
python3 $L lint   --home .feedbacks
python3 $L reap   --home .feedbacks --apply
python3 $L prune  --home .feedbacks --max-live 40 --apply
python3 $L normalize --home .feedbacks --apply   # /home/<user> -> ~
python3 $L brief  --home .feedbacks --kind workflow --max 10
```

Exit codes: `0` ok, `2` schema, `3` evidência não encontrada, `4` orçamento
(>5 add/run ou >40 vivas), `5` lock.

## Morte e poda

- `reap` avalia cada `kill` contra `runs/index.jsonl`. Condição satisfeita → a
  linha vai para `LEARNINGS.archive.md` com `died_at` e `died_why`.
- `prune` arquiva as de menor `hits` quando passar de 40 vivas.
- **Nada é apagado.** O archive é a história verificável; git versiona os dois.

## Não faça

- Não escreva direto no `LEARNINGS.md` (permissão negada; e seria um fato sem
  gate).
- Não auto-injete este arquivo em prompt: isso recria o custo que ele veio
  resolver.
- Não use `claim` vaga ("ter cuidado com contexto") — vira regra morta.
- Não converta preferência pessoal em learnings: isso é `feedback` → **Não
  fazer**.
