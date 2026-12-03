---
description: Run a thorough, source-heavy investigation on a topic and produce a durable research brief with inline citations.
agent: feynman
---
Run deep research for: $ARGUMENTS

Load the `research-run` skill and follow its contract (slug, layout, plan-first, verification ladder). Kind: **survey**.

## Artefatos deste comando

- `.../outputs/.plans/<slug>.md` — plano
- `.../outputs/.drafts/<slug>-draft.md` — rascunho (seu)
- `.../outputs/.drafts/<slug>-draft.verifier.md` — patch de citações (`verifier`)
- `.../outputs/<slug>.md` ou `.../papers/<slug>.md` — entrega
- `.../outputs/<slug>.provenance.md` — sidecar

## 1. Escala (decida antes de alocar)

| Situação | Estratégia |
|---|---|
| Fato único, "o que é X", 3–10 tool calls | busca direta, você mesmo |
| Comparação de 2–3 itens | 2 `researcher` |
| Survey amplo / multi-facetado | 3–4 `researcher` |
| Multi-domínio complexo | 4–6 `researcher` |

Nunca infle um explainer em survey multi-agente. Se escolher busca direta, não
despache `researcher` — e o `verifier`/`reviewer` também são dispensáveis: você
cita e revisa, registrando os checks no próprio artefato.

## 2. Evidência

- Prefira abstracts, HTML, docs oficiais e metadados; full text só para o que
  sustenta a conclusão.
- Busca direta: mínimo 3 queries distintas (definição/histórico, mecanismo/fórmula,
  uso atual/comparação) e grave as notas em `.drafts/<slug>-research-direct.md`.
- Com subagentes: um brief por `researcher` com o path de saída
  (`.drafts/<slug>-research-<key>.md`); despache em paralelo no mesmo bloco.
- Verifique cada arquivo no disco; retorno de filho não é prova de arquivo.

## 3. Síntese (sua, não delegada)

Escreva `.drafts/<slug>-draft.md`: sumário executivo, achados por pergunta/tema,
caveats e divergências, perguntas abertas. Sem fonte inventada, sem número sem
origem.

## 4. Verificação e entrega

- `verifier` → `.verifier.md`; `reviewer` depois do patch; `prover` se houver
  números/benchmarks. FATAL corrige e repete uma passada.
- Entrega: `<slug>/outputs/<slug>.md` (ou `papers/`) + provenance; conferir no
  disco antes de responder. `Verification: BLOCKED` quando não foi possível checar.
