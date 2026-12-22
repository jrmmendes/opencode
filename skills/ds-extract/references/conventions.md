# Convenções — `@mnds/design-system-rn` e apps RN + FSD

Referência para a skill `ds-extract`. Confirme sempre no código real antes de
aplicar (o repo pode evoluir).

## Design system (`DS_DIR`, normalmente `../design-system-rn`)

- **Pacote**: `@mnds/design-system-rn`, ESM (`"type": "module"`), entrada
  `src/index.ts`, `main/module/types` em `lib/` (build `bob build`).
- **Build**: `pnpm build` (`bob build`) em `DS_DIR`. O app consome
  `file:../design-system-rn`; mudanças só aparecem no app após build do DS +
  `pnpm install` no app.
- **Typecheck**: `pnpm typecheck` (`tsc --noEmit`) quando disponível.
- **Exports**: `src/index.ts` com exports nomeados `export * from "./<Nome>"`.
  Só primitivas reutilizáveis (tokens, motion, ícones, UI); nada de domínio.
- **Tokens**: `src/tokens.ts` com `as const`: `colors`, `gradients`, `spacing`,
  `radius`, `fontSize`, `lineHeight`, `font`, `shadow`, `motion`/`duration`
  (conforme o arquivo). **Use somente tokens**, nunca hex/números mágicos
  hard-coded no componente.
- **Componente**:
  - arquivo `src/<Nome>.tsx`;
  - `StyleSheet.create` no fim do arquivo;
  - props tipadas exportadas (`<Nome>Props`);
  - `Pressable` como função `({ pressed }) => [...]` (ou estado controlado
    quando a animação exigir), com estado `pressed` visual;
  - acessibilidade: `accessibilityRole`, `accessibilityLabel`,
    `accessibilityState` quando aplicável;
  - genérico, sem regra de negócio do app; wrappers finos específicos do app
    ficam no app;
  - se o arquivo local estender um primitivo do DS (ex.: `Sheet` local com
    `ToastHost` + gesto), **unificar no DS** via prop/slot mantendo
    compatibilidade com os usos atuais, em vez de duplicar.
- **Lógica pura e testes**:
  - extrair helpers puros (ex.: `sheet-gesture.ts`) junto com o componente;
  - testes de lógica pura em `*.test.ts` (Vitest), migrados para o DS;
  - na primeira migração de teste, montar Vitest no DS: adicionar `vitest` em
    `devDependencies`, script `"test": "vitest run"` (e config se necessário) e
    rodar `pnpm install` no DS.
- **Imagens/Storybook**: fora do escopo; só capturar screenshot se o projeto já
  tiver Storybook (`*.stories.tsx` / `.storybook/`). Sem Storybook, omitir.
- **Impacto em outros apps**: `my-health-app` (e outros consumidores do DS)
  não são refatorados por esta skill; quebras de API só são reportadas.

## App consumidor (RN + FSD v2.1, ex.: `my-guitar`, `my-health-app`)

- **Pré-requisito**: `package.json` com `@mnds/design-system-rn` (normalmente
  `"file:../design-system-rn"`).
- **Estrutura FSD**: `src/app`, `src/pages`, `src/features`, `src/entities`,
  `src/shared`; UI costuma ficar em `src/shared/ui`, `src/features/*/ui`,
  `src/pages/*/ui`, `src/app/ui`.
- **Imports relativos** dentro do app; barrels `index.ts` por slice.
- **Fachada única**: `src/shared/ui/index.ts` faz
  `export * from "@mnds/design-system-rn"` + reexports locais (wrappers finos).
  Componentes extraídos são consumidos via `shared/ui`; wrappers específicos do
  app (ex.: `Sheet` injetando `ToastHost`) permanecem em `src/shared/ui/`.
- **Convenções de UI**: `StyleSheet.create` no fim do arquivo; acessibilidade
  (`accessibilityRole`, `accessibilityLabel`, `accessibilityState`);
  `Pressable` como função `({ pressed }) => [...]`; sem hex hard-coded.
- **Testes**: Vitest só de lógica pura (`*.test.ts`).
- **Verificação**: `pnpm verify` = `vp check && vp test`.
- **Fluxo de dependência local**: após alterar/buildar o DS, rodar
  `pnpm install` no app; esquecer o build mascara erros.
- **Remoção de duplicata**: só remover o arquivo local (e helpers/estilos
  órfãos) depois de migrar todos os consumidores; nenhum barrel `index.ts` pode
  continuar exportando o arquivo removido.

## Markdown de revisão

- Salvar em `.plans/` relativo ao CWD:
  `.plans/<YYYY-MM-DD-HHmm>-ds-extract-<slug>.md`.
- Frontmatter: `implemented: false` / `implemented_at: null` (compatível com
  `consume-plans`). A skill **não** marca `implemented: true`.
- Abrir com `MDPreview` (`open`) e encerrar o turno; aprovação vem em mensagem
  seguinte (multiturno). Não usar `question` para aprovação.
- Ao final da execução, adicionar seção **Resultado** ao mesmo markdown.
