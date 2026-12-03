---
description: Run a literature review on a topic, lab, PI, or author using paper search and primary-source synthesis.
agent: feynman
---
Literature review on: $ARGUMENTS

Load the `research-run` skill (slug, layout, plan-first, verification ladder). Kind: **survey**.

## 1. Identidade (quando for lab/PI/autor)

Se o input nomeia lab, PI, autor ou instituição: **primeiro** resolva a identidade
e a lista de publicações alcançáveis; só depois mapeie a trajetória do corpus.
Grave `<slug>/notes/<slug>-publications.md` com títulos, anos, venues, URLs/DOIs e
lacunas. Você (lead) é dono da resolução de identidade — não delegue.

## 2. Coleta

- `researcher` quando a varredura for ampla; busca direta quando for um tema estreito.
- Saída de cada `researcher` em `<slug>/outputs/.drafts/<slug>-research-*.md`
  (esse path exato no prompt).
- Prefira páginas de publicação do lab, perfis de autor, arXiv/OpenReview/Semantic
  Scholar com URLs estáveis.
- Nada de pular pergunta atribuída: marque `done`, `blocked` ou `superseded`.

## 3. Síntese

- Separe consenso, divergência e questões abertas.
- Corpus de lab/autor: identifique 3–5 trajetórias de pesquisa e os 3–5 papers que
  mais mudaram a direção — por originalidade contrastiva e força metodológica, não
  por prestígio do autor.
- Mermaid só para taxonomia/pipeline/mapa de trajetória com suporte na fonte.
- Proponha próximos experimentos ou leitura de follow-up quando fizer sentido.

## 4. Entrega

- `<slug>/outputs/<slug>.md` + `<slug>/outputs/<slug>.provenance.md`.
- Verificação: `verifier` → `reviewer`; números também ao `prover`.
- Confirme os dois arquivos no disco antes de responder.
