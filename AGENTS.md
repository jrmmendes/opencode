# Regras globais

Valem para todos os agentes, em qualquer projeto.

## Markdown: apresentar com `MDPreview`
Para **mostrar** um Markdown (plano, relatório, README, doc), use a tool
`MDPreview` (`open` com `file:`; `register` + `content`/`slug` sem abrir).
Não rode `md-preview` via shell nem abra com `xdg-open`/`playwright`.
`read`/`grep` continuam certos para raciocinar sobre o conteúdo.

## Planos: perguntar antes do preview
Depois de gravar um plano em `.plans/`, pergunte com `question`
(`header: Preview?`, opções `Sim`/`Não`). `Sim` → `MDPreview open` no arquivo.
Quem recebe um plano de `plan-zed`/`interrogatory` faz essa pergunta por padrão,
salvo se o retorno já trouxer a URL.

## Aprendizado: só com evidência
Aprender entra em `.feedbacks/LEARNINGS.md` exclusivamente via
`python3 ~/.config/opencode/skills/learnings/scripts/learnings.py add`, com
`run` + `control` + `kill` (subagente `scribe`). `edit` nesse arquivo é negado.
Não auto-carregue LEARNINGS em prompt: leia com `learnings.py brief`.

## Fix mecânico antes de prompt
Se o problema tem veredito determinístico (schema, contagem, permissão, cap,
duplicação), corrija em script/plugin/permissão. Prosa de agente é o último
recurso, nunca o primeiro.

## Plano antes de executar
Só como agente **principal**, com input ambíguo/amplo (várias decisões, arquivos
ou etapas): não comece — pergunte com `question` (`header: Plano?`, opções
`plan-zed` (recomendado), `interrogatory`, `Não`).
- `plan-zed` → despache via `subagent` e devolva o plano.
- `interrogatory` é interativo → peça para trocar de agente com **Tab** e
  encerre sem executar. O `plan` embutido continua disponível pelo Tab, mas não
  é oferecido no gate.
- `Não` → execute direto.
Input claro e delimitado, ou você como subagente: pule a pergunta.
