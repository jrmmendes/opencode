# RLM — resumo sem injetar o documento no contexto

Método do `/feynman-summarize`. O documento fica em disco como variável externa;
o contexto lê só janelas limitadas. Pressão de contexto proporcional à janela, não
ao documento.

## Por quê

Acima de ~15k tokens, injetar o documento inteiro degrada o início conforme a
janela enche (context rot). Tier 1 é exceção deliberada: injeção direta é segura
para entradas curtas.

## Knobs

| Flag | Default |
|---|---|
| `--window-size <chars>` | 6000 |
| `--overlap <chars>` | 500 |
| `--tier1-threshold <chars>` | 8000 |
| `--tier2-threshold <chars>` | 60000 |

Valide `window-size > overlap` e `tier1 < tier2`; inválido = pare com erro claro.
Logue uma vez: `[summarize] config window=<w> overlap=<o> tier1=<t1> tier2=<t2>`.

## Tier 2 — RLM-lite (janela sequencial)

O documento fica em disco. Extraia janelas de `<window-size>` chars:

```python
# WHY seek/read: a tool read usa offset de linha, não de caractere.
with open("<slug>/outputs/.<slug>/notes/<slug>-raw.txt", encoding="utf-8") as f:
    f.seek(n * <window-size>)
    window = f.read(<window-size>)
```

Para cada janela: extraia claims e evidência, **aponte** em
`<slug>/outputs/.<slug>/notes/<slug>-notes.md` antes da próxima (checkpoint), e
logue `[summarize] window <N>/<total> done`. Sintetize as notas no artefato final.

## Tier 3 — RLM completo (chunks paralelos)

Cada chunk tem janela própria; nenhum subagente vê mais que `<window-size>` chars.
O overlap existe porque argumentos de várias frases atravessam fronteiras.

### Chunking

```python
import os
os.makedirs("<slug>/outputs/.<slug>/notes", exist_ok=True)
text = open("<slug>/outputs/.<slug>/notes/<slug>-raw.txt", encoding="utf-8").read()
chunk_size, overlap = <window-size>, <overlap>
chunks, i = [], 0
while i < len(text):
    chunks.append(text[i:i + chunk_size])
    i += chunk_size - overlap
for n, chunk in enumerate(chunks):
    with open(f"<slug>/outputs/.<slug>/notes/<slug>-chunk-{n:03d}.txt", "w", encoding="utf-8") as f:
        f.write(chunk)
print(f"[summarize] chunks={len(chunks)} chunk_size={chunk_size} overlap={overlap}")
```

Zero-pad o índice (`chunk-002` antes de `chunk-010`).

### Dispatch

Um `subagent` por chunk (agent `researcher`), no máximo 4 em paralelo. O prompt diz:
leia **só** `.../notes/<slug>-chunk-NNN.txt`; extraia claims, método e evidência;
não use `websearch` nem busque URLs (é resumo de fonte única); marque
`BOUNDARY PARTIAL` se a claim começar/terminar no meio de frase; escreva em
`.../notes/<slug>-summary-chunk-NNN.md`.

Não escreva script de workflow: `subagent` recebe `agent`, `description`, `prompt`
e, opcionalmente, `background`/`model`.

### Agregação

Verifique no disco **cada** `summary-chunk-NNN.md`; índices ausentes viram
`Coverage gaps`. Deduplicate claims entre chunks, prefira a formulação mais
completa e remova `BOUNDARY PARTIAL` quando houver versão inteira no vizinho.
Cobertura parcial com gaps explícitos é melhor que nenhum resumo.
