---
description: Plan a replication workflow for a paper, claim, or benchmark; execute only after an explicit environment choice.
agent: feynman
---
Design a replication for: $ARGUMENTS

Load the `research-run` skill (slug, layout, plan-first, verification ladder). Kind: **quantitative**.

## 1. Extrair e planejar

- `researcher` puxa detalhes de implementação do paper e do código linkado.
- Se existir `CHANGELOG.md`, leia as entradas relevantes antes de planejar/retomar.
- Alvo de treino/benchmark: extraia a receita antes de executar — ligue cada
  resultado alegado ao dataset, método, hiperparâmetros, compute, métrica e path
  de código que o produziu. O que não foi checado vira `unverified`.
- Grave o plano em `<slug>/outputs/.plans/<slug>.md` (aparece no `consume-plans`)
  com o oráculo: **qual check decide se a replicação teve sucesso**.

## 2. Ambiente (pergunte antes de rodar)

Local · branch nova · venv/conda · Docker · Modal (só com `modal` instalado) ·
RunPod (só com `runpodctl` e `RUNPOD_API_KEY`) · **só o plano**.

Não instale pacote, não rode treino nem experimento antes da escolha explícita.

## 3. Executar

Implemente e rode no ambiente escolhido; salve notas, scripts, saídas cruas e
resultados em `<slug>/experiments/`. Só chame de **replicado** se os checks do
plano passarem de fato — senão `BLOCKED`, com o que falhou.

## 4. Registrar e entregar

- `CHANGELOG.md`: objetivo ativo, o que mudou, o que foi checado, próximo passo.
- `prover` reexecuta as claims numéricas que você afirmar (comando + exit code).
- Entrega com `## Sources` (paper, dataset, docs, repo).
