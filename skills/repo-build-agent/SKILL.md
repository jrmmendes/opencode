---
name: repo-build-agent
description: Levanta as convenções do repositório atual (stack, comandos de build/test/lint, layout, estilo, restrições, critérios de aceite) por entrevista one-question-at-a-time e gera o agente `build-local` em `.opencode/agents/build-local.md`, sob medida para o repo. Use quando o usuário pedir um agente de execução local do projeto ("crie um build para este repo") ou quando o repo não tiver executor com as convenções dele. NÃO use para implementar tarefas nem para editar o `build` global.
---

# repo-build-agent — agente `build` local sob medida

Constrói um executor específico do repositório atual: entrevista o usuário,
captura as convenções reais do projeto e grava `.opencode/agents/build-local.md`
no escopo do projeto (nunca no global).

## 1. Pré-checagem

- Rode no **agente primário** que carregou esta skill. **Nunca** despache
  `interrogatory` como subagente: a entrevista é interativa e ele tem `skill:
  deny` (nem carregaria esta skill).
- Se o agente atual tem `edit: deny` (ex.: `orchestrator`), **pare** e peça ao
  usuário para trocar com **Tab** para `build` (ou `harness`).
- Confirme o diretório do projeto (`pwd`) e que existe um repositório de código
  ali. Se o usuário estiver pedindo isso para outro repo, confirme o caminho
  antes de continuar.

## 2. Reconhecimento read-only

Leia **apenas** o necessário e sem despejar conteúdo:

- Manifestos: `package.json`, `pyproject.toml`, `go.mod`, `Cargo.toml`,
  `composer.json`, `Gemfile`, `pom.xml`/`build.gradle*`, `Makefile`, `justfile`.
- Docs e regras: `README*`, `CONTRIBUTING*`, `AGENTS.md`, `.editorconfig`.
- Tooling: `.github/workflows/*`, `.gitlab-ci.yml`, `Dockerfile*`, `.nvmrc`,
  `.tool-versions`, `.pre-commit-config.yaml`, `biome.json`, `ruff.toml`,
  `tsconfig.json`, `eslint.config.*`.
- Agents existentes: `.opencode/agents/` e `.opencode/opencode.json*`.

Monte uma ficha interna com **8 tópicos**, marcando cada item como
**inferido** (com a fonte) ou **desconhecido**. Não trate inferência como fato.

## 3. Entrevista (uma pergunta por turno)

Use a tool `question`, **exatamente uma pergunta por turno**, com opções
concretas quando possível e resposta livre habilitada. Ordem fixa:

1. **Stack/runtime** e versão mínima suportada.
2. **Comandos** de build, test, lint, format e typecheck (inclua o comando de
   teste de um único arquivo, se houver).
3. **Layout/entrypoints** e o que **não** deve ser tocado (gerados, vendor,
   migrations, lockfiles).
4. **Estilo** de código, de testes e de commit (convenção de mensagem/PR).
5. **Restrições**: dependências novas, acesso à rede, Docker, credenciais,
   serviços externos.
6. **Critérios de aceite**: quais comandos precisam passar antes de considerar
   pronto.
7. **Escopo de escrita**: pode editar docs/configs/CI ou só código?
8. **Quando parar e pedir ajuda** (decisões de arquitetura, mudanças de schema,
   anything irreversível).

## 4. Anti-loop (sem teto rígido)

- Nunca repita um tópico já coberto; cada resposta define a próxima pergunta.
- "Não sei" / "decida você" → registre como **suposição marcada** e avance.
- Declare o progresso no `header` do `question` (ex.: `Tópico 3/8`) e convide a
  encerrar ("diga *chega*").
- Resposta vaga não reabre tópico anterior: reformule uma vez e siga.

## 5. Parada

Encerre quando o usuário disser "chega/pronto/pode gerar" **ou** quando os 8
tópicos fecharem. Antes de gravar, apresente um resumo curto (stack, comandos,
limites, suposições) e faça **uma** pergunta:

- `question`: `Deseja que eu gere o agente build-local agora?`
- `header`: `Gerar?`
- `options`: `Sim` e `Não` (resposta livre habilitada).

## 6. Gerar o agente

Grave `.opencode/agents/build-local.md` com a tool `write` (cria diretórios).
Frontmatter **exatamente** neste formato V2:

```yaml
---
description: Executor local do <repo>: <stack>, roda <test/lint/build> antes de concluir e respeita <limites principais>. Use para implementar/refatorar neste repositório.
mode: all
model: opencode-go/deepseek-v4.1-flash
color: "#b8bb26"
---
```

Regras do arquivo:

- **Sem** bloco `permissions` (herda as permissões globais) e **sem** campo V1
  (`name`, `tools`, `temperature`, `permission`).
- `mode: all` para poder ser usado com **Tab** e via `subagent`.
- A `description` é o que o modelo vê ao escolher subagente: diga o que o agente
  faz e quando usar.
- Corpo com seções fixas:
  1. **Papel** — executor do repositório, não planejador.
  2. **Stack & layout** — runtime/versão, entrypoints, o que não tocar.
  3. **Comandos** — tabela `build | test | lint | format | typecheck` com os
     comandos exatos e como rodar um teste isolado.
  4. **Fluxo** — ler antes de editar; mudanças pequenas e focadas; rodar a
     validação relevante; reportar o que mudou e o resultado dos comandos.
  5. **Estilo & testes** — convenções de código, teste e commit.
  6. **Limites** — não tocar em X, não adicionar dependência sem pedir, não
     commitar/push, não rodar comandos destrutivos.
  7. **Critérios de aceite** — comandos que devem passar.
  8. **Suposições** — cada inferência não confirmada, marcada como suposição.

## 7. Conflito

Se `.opencode/agents/build-local.md` já existir, **não sobrescreva** silenciosamente.
Pergunte via `question`:

- `header`: `Conflito`
- `options`: `Sobrescrever`, `Salvar como build-local-2`, `Abortar`.

Se escolher `build-local-2`, ajuste o ID no frontmatter e no nome do arquivo.

## 8. Validar e reportar

1. `read` do arquivo gerado para conferir frontmatter e seções.
2. `opencode api get /api/agent` deve listar `build-local` (ou o ID escolhido).
3. `opencode api get /api/skill` deve listar `repo-build-agent`.
4. Reporte: caminho do arquivo, comandos capturados, suposições em aberto e como
   usar — **Tab** para o agente primário ou `subagent(build-local)`.

Se a API não refletir de imediato, aguarde o recarregamento automático ou use
`/reload`; **nunca** reinicie o serviço.

## Não faça

- Não implemente a tarefa do repo — esta skill só cria o agente.
- Não edite o `build` global nem o `opencode.json` global.
- Não invente comandos: o que não foi confirmado entra como **suposição** ou
  fica marcado como desconhecido.
- Não emita permissões próprias que ampliem o poder do agente gerado.
