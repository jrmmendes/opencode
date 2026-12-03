---
description: Summarize a research source, paper, report, repository README, local artifact, or PDF using the RLM pattern — source stored on disk, never injected raw into context.
agent: feynman
---
Summarize the following research source: $ARGUMENTS

Load the `research-run` skill (slug/layout) e `skills/research-run/references/rlm.md`
(knobs, janela e chunking). Kind: **log** para efeito de verificação — fonte única,
sem `verifier`.

## 1. Fetch, validar, medir

Rode todos os guards antes de escolher tier; falha aqui é barata.

- **URL de repo** (`github.com/owner/repo`, 4 barras): busque o README raw
  (`/main/README.md`, depois `/master/README.md`). Página HTML do repo não serve.
- **URL remota**: `curl -sL -o <slug>/outputs/.<slug>/notes/<slug>-raw.txt <url>`.
  Não use fetch que devolve conteúdo direto ao contexto.
- **Arquivo local/PDF**: copie ou extraia para o mesmo `-raw.txt` (`pdftotext`).
- **Vazio/falhou**: <50 bytes → pare e mostre o erro.
- **Binário**: >1 KB com <100 chars legíveis → pare e diga que parece binário.
- **Saída existente**: se `<slug>/outputs/<slug>-summary.md` já existe, pergunte
  sobrescrever ou trocar slug antes de seguir.

Meça **chars decodificados** (não bytes) e logue
`[summarize] source=<s> slug=<slug> chars=<n>`.

## 2. Tier

| Chars | Tier | Estratégia |
|---|---|---|
| < `tier1-threshold` | 1 | leitura direta (seguro em entrada curta) |
| entre thresholds | 2 | RLM-lite: janelas sequenciais + notas em disco |
| > `tier2-threshold` | 3 | RLM completo: chunks + `researcher` em paralelo |

Logue `[summarize] tier=<N> chars=<n>`. Procedimento de T2/T3 em
`references/rlm.md`. Em T3: um `subagent` por chunk, ≤4 em paralelo, e cobertura
parcial vira `Coverage gaps` — nunca aborte por chunk faltando.

## 3. Formato de saída

Um único artefato, `<slug>/outputs/<slug>-summary.md`:

- cabeçalho: título, **Source**, **Date**, **Tier**
- **Key Claims** — 3–7 asserções
- **Field Context** — onde a fonte se posiciona; não invente background de autor
- **Technical Hinges** — 2–4 decisões em que a fonte se apoia, com contraste
- **Methodology From Primitives** — abordagem, dados, evidência, baselines, falhas
- **Limitations** — o que a fonte admite
- **Follow-up Questions** — 3 que mudariam a próxima decisão
- **Verdict** — o que estabelece, credibilidade, para quem
- **Sources** — a fonte única confirmada
- **Coverage gaps** — só T3 com chunks faltando

Antes de parar, confirme no disco que o resumo existe.
