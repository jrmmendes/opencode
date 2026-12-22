# ARCHITECTURE.md — {{APP_NAME}}

> Documento canônico da skill global `setup-app`. Substitua `{{APP_NAME}}` e `{{DATE}}`; se uma linha ou seção não se aplicar, remova-a. Não reescreva do zero.

## Visão geral

`{{APP_NAME}}` é um app mobile Expo/React Native com TypeScript estrito,
estruturado em Feature-Sliced Design (FSD v2.1), com persistência local em
AsyncStorage e kit de UI próprio em `src/shared/ui`.

## Stack

- Expo SDK 54 (`expo ~54.0.36`) · React Native `0.81.5` · React `19.1.0` · TypeScript `~5.9.2` (`strict` + `noUncheckedIndexedAccess`)
- pnpm `12.26.0` (`packageManager` + `devEngines`) · Node `26` (`.node-version`, `engines: >=20`)
- vite-plus (`vp`) `1.9.0` para check (fmt+lint+typecheck) e test (`vp test`); Vitest `5.1.2`
- Metro (Expo) como único bundler nativo; sem target web/`react-native-web`; `vite-plus` não empacota o app
- Persistência: AsyncStorage (`@react-native-async-storage/async-storage`) via `shared/lib/storage.ts`
- Libs base: `react-native-svg`, `react-native-safe-area-context`, `expo-splash-screen`, `expo-linear-gradient`, `expo-status-bar`
- Kit de UI: local em `src/shared/ui`; design system externo opcional (`@mnds/design-system-rn`) só se extraído sob solicitação

## Feature-Sliced Design

- Camadas e direção de import: `app → pages → features → entities → shared`; import só para baixo.
- API pública: cada slice expõe pelo próprio `index.ts`; proibido importar caminho interno de outra slice (`../outra-slice/ui/X`).
- Sem cross-import entre slices da mesma camada; acoplamento real → uma slice `entities` coesa com a decisão documentada no `index.ts`.
- `shared` sem regra de negócio: tokens, primitivas visuais, storage genérico, formatação e infraestrutura. Regra/modelo de domínio ficam em `entities`/`pages`.
- Como decidir slice: `features` só quando a UI é usada por 2+ páginas (senão `pages/<screen>/ui`); `entities` quando há modelo/tipos compartilhados; documente decisões no `index.ts`.
- Skills globais: consulte a skill global `feature-sliced-design` antes de decidir camadas/slices (metodologia); o setup/estrutura segue a skill global `setup-app`.
- `SafeAreaProvider` fica no shell (`app/App.tsx`); cada página renderiza seu próprio `Screen`.

## Estrutura de pastas

```
{{APP_NAME}}/
  ARCHITECTURE.md
  app.json
  index.ts
  package.json
  pnpm-workspace.yaml            # sem packages (projeto único, sem monorepo)
  tsconfig.json
  vite.config.mts
  .node-version
  .gitignore
  assets/
  src/
    app/                         # shell: App.tsx, navegação em model/, UI fixa em ui/
      ui/BottomNav.tsx           # wrapper do Dock/navbar do shell
    pages/                       # uma slice por tela/aba: model/, ui/, index.ts
    features/                    # opcional: UI reutilizada por 2+ páginas
    entities/                    # modelo de domínio, dados, regras e testes
    shared/
      ui/                        # kit do app: tokens, motion, primitivas, Dock, SVG; index.ts
      lib/                       # infra do app: storage.ts, page-visibility.ts, format-date.ts
```

Opcionais: `features/` só existe com UI usada por 2+ páginas; o diretório irmão
`../design-system-rn` só existe se o design system for extraído sob solicitação
(nesse caso `shared/ui/index.ts` vira fachada). `android/`, `ios/` e `dist/` são
gerados e não são versionados.

## Kit de UI

- Componentes reutilizáveis moram no app em `src/shared/ui` (tokens, motion, primitivas, `Dock`/navbar, SVG com cache); `shared/ui/index.ts` é a API pública do kit.
- `tokens` (`shared/ui/tokens.ts`): cores, espaçamento de 4 pt, raios, tipografia e sombras `as const`; nenhum hex solto em telas.
- Primitivas: `Screen`, `Sheet`, `Button`/`IconButton`, `Accordion`, `Icons`, `Chip`, `Card`, `DeferredMount`, `CachedSvg`, `Dock`; `PageVisibilityProvider` em `shared/lib/page-visibility.ts`.
- Domínio: UI de domínio fica em `shared/ui` apenas quando é componente visual reutilizável do app sem regra de negócio; regra/modelo ficam em `entities`/`pages`.
- `app/ui` só para layout/navegação do shell (ex.: `BottomNav` é wrapper fino do `Dock`).
- Listas longas e homogêneas usam `FlatList` com `keyExtractor` estável; nunca aninhar `FlatList` em `ScrollView` vertical.

## Design system (opcional)

- Padrão app-first: o kit vive em `src/shared/ui`; `@mnds/design-system-rn` só é usado/extraído por solicitação explícita do dev, nunca no setup inicial.
- Se existir: pacote irmão `../design-system-rn` (fora do repo do app; sem git próprio e sem registry), v0.1.0, `"type": "module"`, `react-native: src/index.ts`, build `bob build` (commonjs/module/typescript → `lib/`), só primitivas sem domínio.
- Consumo: `"@mnds/design-system-rn": "file:../design-system-rn"` + `pnpm install`; `src/shared/ui/index.ts` vira fachada (`export * from "@mnds/design-system-rn"` + reexport do domínio do app); `app/ui/BottomNav.tsx` passa `items` ao `Dock`; a lib nunca importa o app.
- Atualização: `pnpm build` na lib + `pnpm install` no app; ao vivo: `link:../design-system-rn` (symlink) + `metro.config.js` com `getDefaultConfig` e `watchFolders` da pasta irmã.
- Extração (só quando solicitado): auditar candidatos sem domínio → mover primitivas ao pacote irmão → manter fachada em `shared/ui/index.ts` → `pnpm build` + `pnpm install` → validar `expo export`.

## Persistência

- Contrato `KeyValueStorage` (`getItem`/`setItem`/`removeItem?`) em `shared/lib/storage.ts`; produção usa AsyncStorage, testes usam storage em memória.
- `entities/<domain>/model/store.ts`: `STORAGE_KEY` própria do app (`"<appId>.v1"` ou equivalente), nunca a chave de protótipo.
- Schema `AppData` com `version` explícita; `seedData()` vazio por padrão (sem item ativo, sem histórico).
- `migrateData(value: unknown): T | null` aditiva e idempotente; distingue `null` explícito (estado válido) de campo ausente/malformado; devolve `null` só para payload inutilizável.
- `loadData`/`saveData` async e nunca lançam: falha de leitura cai em `seedData()`, falha de escrita mantém o estado em memória.
- Testes `store.test.ts` com storage em memória cobrindo round-trip, migração e seed vazio.

## Gates/qualidade

- `pnpm typecheck` (`vp check`) sem warnings.
- `pnpm test` (`vp test`), incluindo store/migração.
- `pnpm verify` (`vp check && vp test`).
- `pnpm exec expo export --platform android` prova o bundle.
- Build release: `pnpm run android:release` instala e abre no device.
- FSD sem imports para cima/cruzados; cada slice tem `index.ts`.
- `git status` limpo de `prototype*/`, `docs/`, `android/`, `ios/`, `dist/`.
- Se o design system existir/mudar: `pnpm typecheck` + `pnpm build` na lib, `pnpm install` no app e novo `expo export`.

## Armadilhas

- `npx expo ...` falha por causa de `devEngines`: use `pnpm exec expo ...` (ou `vp run ...`).
- Gradle: `createBundleReleaseJsAndAssets` fica `UP-TO-DATE` quando só um JSON de dados muda; apague os artefatos de bundle antes de `assembleRelease` (por isso o script `android:release`).
- `display: "none"` não esconde `Modal`: abas montadas ficam ocultas por CSS; sem `PageVisibilityProvider` o sheet de uma aba oculta continua por cima; zere os `Animated.Value` ao ocultar.
- Evite `Modal` aninhado/empilhado; use um sheet por nível ou troque o conteúdo do mesmo sheet.
- Teclado no sheet: `KeyboardAvoidingView` (`padding` no iOS, `height` no Android) + `ScrollView` próprio (`scroll={false}`, `keyboardShouldPersistTaps="handled"`).
- Edge-to-edge: some `insets.bottom`/`insets.top` em superfícies que tocam a borda (docks, barras fixas, conteúdo do sheet).
- Plugin `expo-splash-screen` só entra no build nativo após `prebuild`.
- `docs/**` e `prototype*/**` ficam fora do versionamento e do lint/fmt.
- Hermes/Intl: ICU reduzido; use tabelas pt-BR manuais (`shared/lib/format-date.ts`) em vez de `toLocaleDateString`.
- Se o design system existir: `file:` no pnpm 12 é cópia/hardlink; editar a lib exige `bob build` + `pnpm install` no app (ou `link:` + `watchFolders`).

## Decisões (ADR)

- {{DATE}} — Kit de UI local em `src/shared/ui` — Contexto: componentes reutilizáveis devem morar no app por padrão; design system externo é opcional e só extraído sob solicitação. Consequência: imports via `shared/ui/index.ts`; extração posterior mantém fachada.
- {{DATE}} — FSD com API pública por `index.ts` e sem cross-import — Contexto: evitar acoplamento entre slices e imports para cima. Consequência: `features` só com UI usada por 2+ páginas; acoplamentos reais viram uma slice `entities` coesa com decisão documentada.
- {{DATE}} — Persistência aditiva/idempotente com seed vazio — Contexto: instalações novas começam vazias e upgrades não podem perder dados. Consequência: `AppData.version` explícita, `migrateData` tolerante e `loadData`/`saveData` sem lançar.
- Adicione novas decisões aqui no formato `AAAA-MM-DD — decisão — Contexto: ...; Consequência: ...`.
