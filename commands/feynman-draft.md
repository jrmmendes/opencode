---
description: Turn research findings into a polished paper-style draft with equations, sections, and explicit claims.
agent: feynman
---
Write a paper-style draft for: $ARGUMENTS

Load the `research-run` skill and follow its contract (slug, layout, plan-first, verification ladder). Kind: **paper**.

## Specifics

- Estrutura mínima: título, abstract, problema, trabalho relacionado, método ou
  síntese, evidência/experimentos, limitações, conclusão.
- `writer` só quando o draft nascer de notas já coletadas; você continua dono da
  síntese e da aplicação do patch do `verifier`.
- Tabela Markdown para comparações quantitativas; Mermaid para arquiteturas e
  pipelines; gráfico só com dado rastreável + script salvo ao lado.
- Toda figura/tabela precisa de provenance (URL, nota, artefato ou script).
- Antes de entregar, varra o texto: afirmação mais forte que a evidência → rebaixe
  ou remova; número sem fonte → TODO.

## Entrega

- `<slug>/papers/<slug>.md`, com apêndice `## Sources` (URLs primárias).
- Verificação: `verifier` produz `<draft>.verifier.md`; `reviewer` antes da entrega
  final quando o draft fizer claims de resultado.
