---
name: consume-plans
description: >
  Consome planos persistidos em `.plans/` do diretório de trabalho (CWD): lista
  via tool `question` (resumo + status de implementação; por padrão só os não
  implementados, com a opção "Listar todos (inclui implementados)"), lê e exibe o
  plano escolhido e orienta a execução, finalizando com a marcação
  `implemented: true` / `implemented_at`. Use quando precisar listar/consumir/
  executar um plano pendente de `.plans/` ou marcar um plano como implementado.
---

# consume-plans — Consumir planos de `.plans/`

Lista, seleciona e executa planos persistidos em `.plans/` do diretório de
trabalho (CWD), exibindo o status de implementação de cada um e orientando a
marcação final como implementado (responsabilidade do agente executor: `build`,
`build-local` ou especialista).

## Fluxo

### 1. Verificar `.plans/`

Confirme que `.plans/` existe no CWD e contém arquivos `*.md`. Se a pasta **não
existir** (ou estiver vazia), responda exatamente: **"Não há nenhum plano
disponível"** e **pare**. Não crie a pasta e não invente planos.

### 2. Ler e extrair metadados

Para cada `*.md` em `.plans/`:

- Extraia o frontmatter YAML no topo do arquivo (bloco delimitado por `---`).
- Derive o **título**: o primeiro heading útil (primeiro `# `/`## ` após o
  frontmatter/cabeçalho) e o **resumo curto**: o primeiro parágrafo
  significativo, truncado (~1–2 frases).
- Determine o **status de implementação**: considere implementado **apenas**
  quando o frontmatter tiver `implemented: true`. Ausente, `false` ou valor
  inválido ⇒ **não implementado**.

### 3. Listar via tool `question`

Exiba os planos com a tool `question`:

- **Por padrão**, mostre somente os **não implementados**.
- Inclua sempre uma opção extra **"Listar todos (inclui implementados)"**.
- Cada plano vira uma opção: `label` = título + status (ex.: `Título — pendente`
  ou `Título — implementado`); descrição = resumo curto.
- Habilite **resposta livre**, para o usuário poder indicar um plano fora da
  lista.

### 4. Selecionar e executar

- Se a escolha for **"Listar todos (inclui implementados)"**, reexiba a lista
  **completa** (implementados + não implementados), ainda permitindo seleção
  (volte ao passo 3).
- Ao escolher um plano, **leia e exiba o conteúdo completo** do arquivo.
- **Se o agente que carregou esta skill pode editar** (`edit: allow`): execute as
  etapas descritas no plano.
- **Se ele não pode editar** (ex.: `orchestrator`, com `edit: deny`): não tente
  executar nem editar. Devolva o caminho do plano, um resumo curto e a instrução
  de despachar o executor via `subagent` (`build`, `build-local` se o projeto
  anunciar, ou o especialista do domínio).

### 5. Marcar como implementado (após a execução)

Ao **concluir a execução** do plano, o agente executor (`build`, `build-local` ou
especialista) atualiza o frontmatter do arquivo para:

- `implemented: true`
- `implemented_at: <YYYY-MM-DD>` — obtenha o timestamp **via CLI**, nunca o
  deduza. Rode o comando abaixo no shell e use a saída exata:

  ```bash
  date +%F
  ```

  (Equivalente a `date -I`; produz a data atual em formato ISO `YYYY-MM-DD`.)

Quem planeja (`plan-zed`, `interrogatory`) **nunca** marca como implementado —
essa etapa é exclusiva do executor (`build`/`build-local`/especialista) que
executa o plano.

## Notas

- Planos existentes **sem** frontmatter `implemented` são tratados como **não
  implementados** (sem backfill retroativo).
- A skill apenas lista/seleciona e **instrui** a etapa de marcação; não altera
  arquivos além de orientar o executor (`build`/`build-local`/especialista) a
  gravar o frontmatter atualizado.
- O valor de `implemented_at` **sempre** vem da saída do comando `date` (CLI);
  não use a data "de cabeça" nem a data do contexto do modelo.
