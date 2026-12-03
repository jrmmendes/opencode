---
description: Compare a paper's claims against its public codebase and identify mismatches, omissions, and reproducibility risks.
agent: feynman
---
Audit the paper and codebase for: $ARGUMENTS

Load the `research-run` skill and follow its contract (slug, layout, verification ladder). Kind: **audit**.

## Specifics

- Need both artifacts: paper and repository. If one is missing, pergunte uma vez.
- Compare, claim by claim: método declarado × implementação, defaults, métricas,
  pré-processamento, splits, seeds e tratamento de dados.
- Aponte: código ausente, divergência de default, ambiguidade que muda resultado,
  e risco de reprodução (versão, hardware, dados privados).
- Se o repo não compilar/rodar, isso é `BLOCKED` — não vira "mismatch".

## Entrega

- `<slug>/outputs/<slug>-audit.md`, com `## Sources` (paper + repo, URLs diretas).
- Verificação: qualquer número → `prover`; senão `verifier` quando citar >5 fontes.
