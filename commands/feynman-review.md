---
description: Run an internal research critique with independent reviewer(s) and a proof pass over quantitative claims, producing severity-classified findings and a revision plan.
agent: feynman
---
Review this AI research artifact: $ARGUMENTS

Load `independent-review` (dispatch e independência) e `research-run` (slug, layout,
verificação). Kind: **review** — o artefato revisado **não** é reescrito.

## Artefatos

- plano: `<slug>/outputs/.plans/<slug>-review-plan.md`
- evidência: `<slug>/outputs/.drafts/<slug>-review-evidence.md`
- leitura fria: `<slug>/outputs/.drafts/<slug>-review.md` (do `reviewer`)
- prova: `<slug>/outputs/<slug>-proof.md` (do `prover`, se houver números)
- entrega: `<slug>/outputs/<slug>-review.md`

## Workflow

1. Plano com critérios, tipo de fonte e os checks necessários (claims, figuras,
   métricas, código/dados).
2. Inspecione o artefato direto (arquivo, PDF, arXiv, URL). PDF ilegível → registre
   e siga em modo degradado.
3. Notas de evidência com claims citadas, método observado, métricas e cada
   source path/URL inspecionado.
4. `reviewer` recebe **só** paths do artefato e da evidência. Se o artefato for
   grande, passe antes pelo `verifier` (`*.verifier.md`) e mande o reviewer ler a cópia.
5. Se houver números, `prover` com a lista explícita de claims; sem exit code, sem
   veredito — o número não entra na review.
6. Escreva a review única com: resumo, forças, críticos, maiores, menores,
   reprodutibilidade, anotações inline, recomendação, `## Proof`, `Sources`.
7. Sem evidência: entregue mesmo assim, marcando as seções afetadas
   `Verification: BLOCKED` e separando bloqueio de fraqueza real.
8. Confirme o arquivo final no disco antes de responder.

Nunca declare a review completa sem o arquivo, e nunca edite o artefato revisado.
