# Schema de `LEARNINGS.md`

## Linha

```
- <id> | <date> | <scope> | <kind> | <claim> | run=<ses>@<seq> report=<path> | control=<texto> | kill=<condição> | <hits>
```

Separador exato: ` | ` (espaço-pipe-espaço). `claim` e `control` não podem
conter `|`.

## `kill` — gramática

| Forma | Semântica | Exemplo |
| --- | --- | --- |
| `ko_when <métrica> <op> <valor> for <n>runs` | morre quando a condição vale nos últimos `n` runs do índice | `ko_when target_share>=0.6 for 2runs` |
| `ttl:<n>runs` | morre `n` runs depois do run que a originou | `ttl:30runs` |
| `signal:<kind>:<ref>` | morre quando o sinal `<ref>` aparecer (avaliação manual) | `signal:failure:no-priming` |

`<op>` ∈ `>=`, `<=`, `>`, `<`, `==`.

## Métricas

| Métrica | Fonte | Direção saudável |
| --- | --- | --- |
| `target_share` | `runs/index.jsonl` | alto (≥0.6) |
| `paperwork_share` | idem | baixo |
| `context_reload_ratio` | idem | baixo (hoje ~0.9) |
| `tokens_per_target_step` | idem | baixo |
| `steps` | `steps.total` | depende da tarefa |
| `steps_target` | `steps.target` | comparar com `steps` |
| `steps_paperwork` | `steps.paperwork` | baixo |

## Exemplos

Admissível:

```
- L-g-0012 | 2026-12-02 | global | cost | não carregar LEARNINGS em prompt; usar brief sob demanda | run=ses_abc@12 report=.feedbacks/global/2026-12-02-1010.md | control=ses_def: brief 1.2KB vs 26KB always-on | kill=ko_when always_on_est_tokens<2000 for 3runs | hits=0
```

Rejeitável (e por quê):

| Linha | Exit |
| --- | --- |
| `... | control= | ...` | 2 — controle vazio |
| `... | kill=quando fizer sentido | ...` | 2 — kill não parseável |
| `... run=ses_abc@9999 ...` | 3 — seq não existe |
| 6ª linha com o mesmo `run=ses_abc@12` | 4 — orçamento por run |
| 41ª linha viva | 4 — orçamento global |
