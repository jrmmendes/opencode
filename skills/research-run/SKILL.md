---
name: research-run
description: Contrato único dos runs de pesquisa do agente `feynman` — slug, layout de artefatos, plano primeiro, escada de verificação, provenance e modo degradado. Use ao executar qualquer comando `/feynman-*`.
---

# Research run — contrato único

Todo comando `/feynman-*` usa este contrato. O comando diz **o que** produzir; esta
skill diz **como** (nome, caminho, verificação). Não repita estas regras no comando.

## 1. Slug

Derive do input: minúsculas, hífens, sem palavras de enchimento, **≤5 palavras**.
Ele nomeia todos os arquivos do run. Reaproveite o slug de um run existente do
mesmo tema em vez de criar outro.

## 2. Layout

```
<slug>/outputs/.plans/<slug>[-<kind>].md     plano (só se o run planeja)
<slug>/outputs/.drafts/<slug>-*.md           intermediários
<slug>/notes/                                notas, logs, corpus
<slug>/experiments/                          código e saídas de execução
<slug>/papers/<slug>.md                      draft paper-style
<slug>/outputs/<slug>[-<kind>].md            entrega final
<slug>/outputs/<slug>.provenance.md          sidecar (quando o run cita fontes)
```

Ponto-final: nunca invente um caminho novo; se precisar, o comando especifica.

## 3. Plano primeiro

Quando o run tem mais de ~10 tool calls previstos, grave o plano antes de
pesquisar: perguntas-chave, evidência necessária, decisão de escala, ledger de
tarefas e log de verificação.

- Resuma o plano em 2 linhas e **continue no mesmo turno**.
- Só peça confirmação se o usuário pediu para revisar o plano antes.
- Nunca termine um turno apenas anunciando o próximo passo.

## 4. Escada de verificação

| Tipo de artefato | Verificação obrigatória |
|---|---|
| Quantitativo (números, benchmarks, tempos, tamanhos) | `verifier` → `reviewer` → `prover` |
| Síntese com fontes (survey, comparação, literatura) | `verifier` → `reviewer` (busca direta ≤10 calls: autochecagem registrada no artefato) |
| Draft / paper | `verifier` (e `reviewer` antes da entrega final) |
| Receita / auditoria com >5 fontes ou qualquer número | `verifier`; números também vão ao `prover` |
| Log / diário | nenhuma |

Regras da escada:

- `verifier` escreve **apenas** `<artefato>.verifier.md` e lista remoções em
  `## Removed`. Quem aplica o patch é o lead.
- `reviewer` não escreve nada e não recebe as instruções de quem escreveu.
- `prover` recebe a lista explícita de claims e devolve `comando | exit | verdict`.
  Sem exit code, não é prova.
- Ordem fixa: nunca rode `verifier` e `reviewer` em paralelo.

## 5. Provenance

Quando o run cita fontes, escreva `<slug>/outputs/<slug>.provenance.md`:

```markdown
# Provenance: [tema]
- **Data:** [YYYY-MM-DD]
- **Rodadas:** [n]
- **Fontes consultadas / aceitas / rejeitadas:** [n ou lista]
- **Verificação:** [PASS / PASS WITH NOTES / BLOCKED]
- **Plano:** <caminho>
- **Arquivos usados:** [lista]
```

## 6. Modo degradado

Falha de capacidade (PDF, fetch, dataset, ambiente) não encerra o run:

- registre o que falhou e continue com o que existe;
- entregue o artefato mesmo parcial, com `Verification: BLOCKED` nas seções
  afetadas;
- separe **bloqueado** de **fraqueza real** do objeto estudado;
- **nunca** termine só com explicação no chat: sempre um arquivo em disco.

## 7. Handoff para subagentes

- Passe **paths** e o formato de retorno; nunca o raciocínio de quem escreveu.
- Um retorno de subagente não é prova de arquivo: verifique no disco.
- `background` é lançamento, não resultado: colete antes de sintetizar.
- Cada filho escreve no path que você deu; caminho ausente = tarefa falhada.

## 8. Entrega

- Toda entrega termina com `Sources` com URLs diretas (ou o path local).
- Afirmação sem fonte: remover, rebaixar para inferência, ou marcar TODO.
- `verified`, `confirmed`, `reproduced` só com evidência anexa.
- Resposta final curta: link do artefato, do provenance e o que ficou bloqueado.
