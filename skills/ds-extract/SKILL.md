---
name: ds-extract
description: >
  Extrai componentes locais de um app React Native com Feature-Sliced Design
  para o design system `@mnds/design-system-rn` (my-guitar, my-health-app):
  detecta candidatos/duplicatas, gera markdown de revisão em `.plans/` com
  preview, aguarda aprovação humana, extrai para o DS, refatora consumidores e
  remove a duplicata local. Use ao acionar `/ds-extract` ou quando pedirem para
  extrair/mover um componente local para o design system ou eliminar padrões
  duplicados usando `@mnds/design-system-rn`.
---

# ds-extract — extrair componentes locais para `@mnds/design-system-rn`

Fluxo **obrigatório** e multiturno:

**detectar → markdown de revisão (template) → preview + fim do turno →
aprovação humana → extrair para o DS → refatorar o app e remover duplicata →
gates → resultado.**

Detalhes de template e convenções:
- `~/.config/opencode/skills/ds-extract/references/template.md`
- `~/.config/opencode/skills/ds-extract/references/conventions.md`

## Pré-requisitos (abortar com mensagem clara se falhar)

1. O CWD é um app React Native com FSD e consome `@mnds/design-system-rn`:
   leia `package.json` e exija a dependência `"@mnds/design-system-rn"`.
   Se ausente, responda que a skill só vale para apps RN+FSD que consomem
   `@mnds/design-system-rn` e **pare** sem alterar arquivos.
2. Localize o repositório do DS: resolva o valor em `dependencies`/`devDependencies`
   (normalmente `file:../design-system-rn`) relativo ao CWD; confirme que existe
   `src/index.ts` e `src/tokens.ts` (ou `package.json` com nome
   `@mnds/design-system-rn`). Use esse caminho como `DS_DIR` no restante do fluxo.
3. Confirme a fachada `src/shared/ui/index.ts` (ou equivalente FSD) que
   reexporta o DS. Se o app não tiver fachada, trate como risco estrutural.

## Fluxo

### 1. Detecção

Monte o conjunto de candidatos com evidência. **Julgamento é do agente**;
não crie script auxiliar salvo se a varredura se mostrar lenta/imprecisa.

**Com argumento** (`$ARGUMENTS` = caminho de arquivo/componente ou nome):
- Localize o arquivo em `src/` (aceite caminho relativo/absoluto ou busca por
  nome do componente/arquivo).
- Leia a implementação completa.
- Mapeie usos com `grep`/busca por imports e pelo nome do componente/estilos.
- Procure duplicatas: outro arquivo com mesma estrutura de `StyleSheet`, mesmo
  padrão de `Pressable`, ou quase-cópia de primitiva do DS (`DS_DIR/src/`).

**Sem argumento** (varredura de `src/`):
- Priorize `src/shared/ui`, `src/features/*/ui`, `src/pages/*/ui`, `src/app/ui`.
- Liste **todos** os candidatos (sem corte/top-N) que tenham:
  - componente/padrão repetido em 2+ lugares (mesma estrutura de `StyleSheet`,
    mesmo padrão de `Pressable`/estado `pressed`, segmented control, chips
    interativos, option rows, botões circulares 44dp etc.); ou
  - wrapper local que duplica/estende um primitivo do DS (comparar com
    `DS_DIR/src/`); ou
  - componente genérico e reutilizável sem regra de negócio que faça sentido
    no DS.

Para **cada** candidato registre (com `arquivo:linha`):
- origem (arquivos/linhas);
- evidência de reuso/duplicação (consumidores, ocorrências);
- equivalente existente no DS (arquivo do DS) ou “não existe”;
- proposta preliminar de API (nome, props, variantes, exports);
- tokens/estilos envolvidos;
- riscos/impacto (inclusive outros apps que consomem o DS);
- critérios de verificação.

### 2. Markdown de revisão + preview

1. Preencha `references/template.md` e grave em:
   `.plans/<YYYY-MM-DD-HHmm>-ds-extract-<slug>.md`
   - timestamp via shell: `date +%Y-%m-%d-%H%M` (não deduza);
   - `slug` kebab-case ≤ 40 chars (ex.: `varredura` ou nome do componente);
   - **nunca sobrescreva**: se existir, use sufixo `-2`, `-3`…
   - frontmatter obrigatório: `implemented: false` / `implemented_at: null`.
2. Estrutura (ver template): cabeçalho com timestamp/comando/projeto/escopo;
   um bloco por componente com `## <NomeProposto>`, imagem quando disponível
   e resumo curto; detalhes dentro de `<details><summary>Detalhes</summary>`
   (Origem, API proposta, Consumidores e duplicatas, Tokens/estilos, Riscos e
   impacto, Critérios de verificação); seção final de Pendências/perguntas e
   instrução de aprovação. Sem argumento, liste **todos** os candidatos.
3. **Imagem (opcional)**: procure `*.stories.tsx` do componente no projeto ou
   `.storybook/`. Se existir Storybook, capture screenshot do jeito mais
   simples disponível (preferir caminho direto; senão abrir Storybook com
   `playwright` e capturar o `iframe`/canvas do story). Sem setup de Storybook,
   **omita a imagem** (não bloqueie o fluxo; não construa Storybook).
4. Abra o markdown com `MDPreview` (`open`, `file:` com o caminho do arquivo)
   e **encerre o turno**. **Não use `question` para aprovação.**

### 3. Aprovação (multiturno)

1. Aguarde a próxima mensagem do usuário.
2. Se pedir ajustes (API, escopo, nomes, adicionar/remover componente, destino):
   edite o **mesmo** markdown, reabra o preview com `MDPreview` e encerre o
   turno novamente.
3. Só execute quando houver aprovação explícita (“aprovado”, “sim”, “pode
   executar”).
4. Aprovação parcial (lista de componentes): execute **apenas os aprovados** e
   mantenha os demais no markdown como pendentes.

### 4. Extração para o design system

Para cada componente aprovado (convenções completas em `references/conventions.md`):

1. Crie `DS_DIR/src/<Nome>.tsx` (ou pasta equivalente à convenção do DS):
   - genérico, sem regra de negócio, usando apenas tokens do DS (`colors`,
     `spacing`, `radius`, `fontSize`, `lineHeight`, `font`, `shadow`, `motion`
     etc.), `StyleSheet.create` no fim do arquivo, props tipadas `XxxProps`,
     acessibilidade (`accessibilityRole`, `accessibilityLabel`,
     `accessibilityState`) e `Pressable` com estado `pressed`.
   - Sem hex hard-coded; se faltar token, **preferir token existente**;
     token novo só se indispensável e registrar a decisão no relatório (e
     validar com o usuário antes de aplicar em massa).
   - Se a versão local estender um primitivo do DS (ex.: `Sheet` + `ToastHost`
     + gesto), **unifique no DS** em vez de duplicar: incorpore o extra como
     prop/slot (`children`/`footer`/render prop) mantendo compatibilidade com
     os usos atuais.
   - Extraia lógica pura (ex.: `sheet-gesture.ts`) junto com o componente e
     **migre os testes existentes (`*.test.ts`) para o DS**. Na primeira vez
     que precisar de testes, monte Vitest + script `test` no DS.
2. Exporte em `DS_DIR/src/index.ts` (`export * from "./<Nome>"`), preservando o
   estilo atual de exports nomeados.
3. Build do DS em `DS_DIR`: `pnpm build` (ou `npx bob build`); corrija erros
   simples de tipo/estilo.

### 5. Refatoração do app (consumidores + remoção de duplicata)

1. Reinstale a dependência local no app: `pnpm install` (resolve
   `file:../design-system-rn`).
2. Atualize a fachada `src/shared/ui/index.ts` se o componente extraído
   precisar de wrapper fino específico do app (ex.: injetar `ToastHost` no
   `Sheet`); o wrapper fica em `src/shared/ui/` e reexporta o componente do DS.
3. Troque todos os imports/consumidores listados no relatório para o
   componente do DS (via fachada `shared/ui`), ajustando props conforme a API
   aprovada.
4. Remova o arquivo local duplicado (e helpers/estilos órfãos) **somente após**
   todos os consumidores migrarem; garanta que nenhum barrel `index.ts` continue
   exportando o arquivo removido.
5. Remova as duplicações do escopo aprovado (ex.: segmented, chips, option
   rows) nos arquivos listados, substituindo pelo componente do DS.
6. Impacto em outro app consumidor (ex.: `my-health-app`): se a mudança quebra
   API usada por ele, **apenas reporte** no resumo final; **não refatore outro
   repositório**.

### 6. Gates e encerramento

1. Rode no app: `pnpm verify` (`vp check && vp test`); e `pnpm build` no DS.
2. Correções automáticas permitidas: import, tipo, lint, estilo simples,
   formato de props, exports, ajustes de teste de lógica.
3. Falhas estruturais (API incompatível, design do componente, quebra de
   contrato entre componentes, decisão de token, impacto em outro app, teste
   vermelho por mudança de comportamento): **pare**, reporte o que falhou com
   comando + saída relevante e coordene com o dev em fluxo padrão (multiturno,
   uma decisão por vez, sem `question` a menos que o dev peça).
4. Atualize o markdown de revisão em `.plans/` com uma seção **Resultado** (o
   que foi extraído, arquivos criados/alterados/removidos, gates com resultado,
   pendências). **Não marque `implemented: true`** — isso cabe ao executor/
   `consume-plans`.
5. Ao final do fluxo, se houver fato candidato com evidência (run salvo +
   controle + condição de morte), registre via `feedback`/subagente `scribe`.
6. Resumo final no chat: arquivos do DS, arquivos do app alterados/removidos,
   verificações executadas, impacto em outros apps e itens em aberto.

## Não faça

- Não pule a revisão humana nem o preview.
- Não use `question` para aprovação.
- Não marque `implemented: true` no markdown de revisão gerado.
- Não crie Storybook nem extraia componentes de domínio/regra de negócio.
- Não refatore `my-health-app` ou outro app consumidor.
