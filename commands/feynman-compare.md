---
description: Compare multiple sources on a topic and produce a source-grounded matrix of agreements, disagreements, and confidence.
agent: feynman
---
Compare sources for: $ARGUMENTS

Load the `research-run` skill and follow its contract (slug, layout, verification ladder). Kind: **comparison**.

## Specifics

- Defina as dimensões da matriz antes de coletar (source, claim, tipo de evidência,
  caveats, confiança).
- Use `researcher` quando o conjunto de fontes for amplo; busca direta quando forem 2–3.
- Tabela Markdown para métricas; Mermaid para método/arquitetura **só** quando a
  estrutura tiver suporte na fonte.
- Separe explicitamente **concordância**, **discordância** e **incerteza** — não
  dilua divergência em "há visões diferentes".

## Entrega

- `<slug>/outputs/<slug>-comparison.md`, com `## Sources` para toda fonte usada.
- Verificação: `verifier` → `reviewer` (síntese com fontes); números também ao `prover`.
