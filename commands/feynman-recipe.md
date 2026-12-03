---
description: Find ranked, implementable ML training recipes backed by papers, datasets, docs, and code.
agent: feynman
---
Find implementable ML training recipes for: $ARGUMENTS

Load the `research-run` skill (slug, layout, plan-first, provenance). Kind: **quantitative**
— números vão ao `prover`.

## 1. Pesquisar

- `researcher` quando o sweep paper/código for amplo; direto quando for estreito.
- Comece por **evidência de resultado**, não por scripts de exemplo.
- Para cada abordagem promissora, ligue o resultado observado à receita exata:
  paper, benchmark, dataset, método, hiperparâmetros, compute, path de código, docs.

## 2. Validar

- Dataset: disponibilidade, splits/colunas, licença, formato compatível. Não checado
  = `unverified`, nunca "utilizável".
- Código: prefira docs oficiais atuais e repos mantidos; registre arquivo, função,
  classe e comando.

## 3. Entregar

Brief em `<slug>/outputs/<slug>-recipe.md`, com notas em
`.drafts/<slug>-recipe-research.md` e provenance ao lado. O brief tem:

- **Recommendation** — a receita a tentar primeiro e por quê.
- **Ranked table** — paper, resultado, dataset, método, hiperparâmetros, compute,
  código/docs, status (`verified` / `unverified` / `blocked` / `inferred`).
- **Dataset notes**, **Implementation plan** mínimo, **Known gaps**, **Sources**.

Não chame nada de state of the art, replicado ou pronto para produção sem o check
que prove. `verifier` quando houver >5 fontes ou qualquer número; `prover` para os
números que sustentam o ranking.
