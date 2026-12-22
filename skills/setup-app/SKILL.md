---
name: setup-app
description: Configura e estrutura apps Expo/React Native com vite-plus (`vp`), Feature-Sliced Design v2.1 e gera `ARCHITECTURE.md`; opcionalmente consome/extrai design system em pacote irmão (`@mnds/design-system-rn`) sob solicitação (stack, configs, árvore FSD, kit de UI, persistência e gates). Use ao iniciar app Expo/React Native, configurar `vp`/vite-plus, aplicar FSD em React Native, gerar/atualizar ARCHITECTURE.md, estruturar repo mobile ou portar protótipo para app; NÃO use para apps web sem Expo (use `feature-sliced-design`), nem para editar uma tela ou componente isolado.
---

# Expo + vite-plus + FSD — setup de app mobile

Template acionável para apps Expo (Expo SDK 54, RN 0.81, React 19, `vp` 1.9,
FSD v2.1). Para regras, camadas e decisões de FSD em si, carregue a skill global
`feature-sliced-design`; aqui ficam só as decisões específicas de
React Native/Expo e o passo a passo do repo. **Padrão: kit de UI no próprio app
(`shared/ui`)**; design system externo é opcional e só sob solicitação (§5).

## 1. Stack e papéis

| Item | Versão / papel |
| --- | --- |
| Expo SDK | 54 (`expo ~54.0.36`) |
| React Native | `0.81.5` |
| React | `19.1.0` |
| TypeScript | `~5.9.2`, `strict` + `noUncheckedIndexedAccess` |
| pnpm | `12.26.0` via `packageManager` + `devEngines` |
| Node | fixado em `.node-version` (`26`, `engines: >=20`) |
| vite-plus (`vp`) | `1.9.0` — **check (fmt+lint+typecheck) e test** |
| Vitest | `5.1.2` — rodado por `vp test` |
| Metro (Expo) | **único bundler nativo**; não há target web nem `react-native-web` |
| Design system | **Opcional** — `@mnds/design-system-rn` v0.1.0 em pacote irmão `../design-system-rn`, só sob solicitação explícita (§5) |
| Libs do app | `react-native-svg`, `react-native-safe-area-context`, `expo-splash-screen`, `expo-linear-gradient`, `expo-status-bar`, AsyncStorage (`@react-native-async-storage/async-storage`) |

Regra: `vite-plus` **não** empacota o app. Nunca crie `vite.config` para
bundle, entrypoint web ou `index.html`; o bundle é `expo prebuild` + Metro/Gradle.

## 2. Setup passo a passo

1. **Criar o app Expo** (blank TypeScript) e trocar o gerenciador para pnpm.
2. **`package.json`**: `"main": "index.ts"`; scripts:
   - `start`: `expo start`
   - `android`: `expo run:android`
   - `ios`: `expo run:ios`
   - `prebuild`: `expo prebuild -p android`
   - `android:release`: remove os artefatos de bundle JS (`android/app/build/generated/assets/createBundleReleaseJsAndAssets` e `.../intermediates/assets/release/mergeReleaseAssets/index.android.bundle`), roda `cd android && ./gradlew assembleRelease`, volta e instala o APK com `adb install -r android/app/build/outputs/apk/release/app-release.apk`.
   - `typecheck`: `vp check` · `test`: `vp test` · `verify`: `vp check && vp test`
   - `packageManager: "pnpm@12.26.0"`, `devEngines.packageManager` (pnpm) e `devEngines.runtime` (node, `onFail: "download"`), `engines.node: ">=20.0.0"`.
   - **Não** adicione `@mnds/design-system-rn` no setup inicial; só inclua se houver solicitação explícita de extração/uso (§5).
3. **`.node-version`** com a major do Node (ex.: `26`). Opcional:
   `pnpm-workspace.yaml` com `minimumReleaseAgeExclude` para `vite-plus` e os
   binários `@voidzero-dev/vite-plus-*` se o pnpm bloquear releases novas.
   **Sem workspace/monorepo**: o app é projeto único; não adicione `packages`.
4. **`vite.config.mts`** com `defineConfig` de `vite-plus`:
   - `lint.ignorePatterns`: `android/**`, `ios/**`, `dist/**`, `node_modules/**`, `.expo/**`, `docs/**`, `prototype*/**` e JSONs de dados copiados literalmente do protótipo (ex.: `src/entities/<domain>/data/**`).
   - `lint.options`: `{ typeAware: true, typeCheck: true }`.
   - `fmt.ignorePatterns`: mesma lista + `assets/**` e JSONs de dados (`.../data/**/*.json`) para não reformatar byte a byte.
   - `test`: `include: ["src/**/*.test.ts", "src/**/*.test.tsx"]`, `environment: "node"`.
5. **`tsconfig.json`**: `extends: "expo/tsconfig.base"`; `strict: true`,
   `noUncheckedIndexedAccess: true`; `include: ["**/*.ts", "**/*.tsx"]`;
   `exclude: ["node_modules", "android", "ios", "dist", "prototype", "prototype-2"]`
   (acrescente cada `prototype*`).
6. **`index.ts`**: só `registerRootComponent(App)` importando `./src/app/App` —
   o entrypoint raiz aponta para o shell em `src/app`, não para a raiz.
7. **`app.json`**: `scheme` próprio, `android.package` (`com.<autor>.<app>`),
   `android.edgeToEdgeEnabled: true`, `newArchEnabled: true`,
   `backgroundColor` igual ao token `bg`, plugin `expo-splash-screen` com
   `image`, `imageWidth`, `backgroundColor` e variante `dark`,
   `android.adaptiveIcon` com `foregroundImage`, `backgroundColor`,
   `monochromeImage`.
8. **`.gitignore`**: `node_modules/`, `.expo/`, `dist/`, `web-build/`,
   `expo-env.d.ts`, `.vite/`, `.vp/`, `coverage/`, `*.tsbuildinfo`,
   `/android` e `/ios` gerados por `prebuild`, mais `docs/` e cada
   `prototype*/` (não versionar protótipo nem docs de trabalho).
9. **`pnpm install`** e valide com `vp check` antes de escrever a primeira tela.
10. **Copiar `ARCHITECTURE.md` padronizado** (obrigatório): copie
    `references/ARCHITECTURE.md` desta skill (relativo a
    `~/.config/opencode/skills/setup-app/`) para `<repo>/ARCHITECTURE.md` e
    substitua apenas `{{APP_NAME}}` (e `{{DATE}}`; ajuste versões só se a stack
    diferir do padrão). O arquivo em `references/` é a fonte canônica — não
    reescreva o doc do zero; se uma linha não se aplicar, remova-a. Mantenha-o
    atualizado ao mudar estrutura, camadas/slices, kit, persistência ou
    decisões arquiteturais; o doc cita as skills globais `feature-sliced-design`
    e `setup-app`.

## 3. Estrutura FSD do repo

```
src/
  app/                  # shell: App.tsx, navegação (model/), UI fixa (BottomNav)
  pages/
    <screen>/           # screen-level; uma página por aba
      model/            # lógica pura + *.test.ts
      ui/               # telas e subcomponentes exclusivos
      index.ts          # API pública da slice (props + componente)
    <screen-2>/  <screen-3>/
  features/
    <shared-flow>/      # UI reutilizada por 2+ páginas
      model/  ui/  index.ts
  entities/
    <domain>/           # modelo de domínio + dados + regras + testes
      data/             # JSONs do protótipo (congelados)
      model/            # regras, store + *.test.ts
      index.ts          # API pública (única porta para pages)
  shared/
    ui/                 # kit do app: tokens, motion, primitivas, Dock, SVG; API em index.ts
    lib/                # infra do app: storage, page-visibility, format-date
```

Regras específicas:

- Import só para baixo (`app → pages → features → entities → shared`).
- Cada slice expõe só o que está no próprio `index.ts`; import de caminho
  interno (`../outra-slice/ui/X`) é proibido.
- `shared` não contém regra de negócio: tokens, primitivas visuais, storage
  genérico, formatação e infra. Lógica de domínio vai em `entities`.
- **Cross-import proibido** entre slices da mesma camada. Prefira uma única
  slice `entities` coesa quando há acoplamento real (tipos compartilhados entre
  fluxos) e **documente a decisão no `index.ts`** da slice.
- `features` só existe quando a UI é realmente usada por 2+ páginas; caso
  contrário fica em `pages/<screen>/ui`.
- Não duplique `SafeAreaProvider` nem `Screen`: o `SafeAreaProvider` fica no
  shell (`app/App.tsx`), e cada página renderiza seu próprio `Screen`.

## 4. Kit de UI reutilizável (no app)

Padrão: componentes reutilizáveis vivem **no app**, em `src/shared/ui`, como
qualquer código do projeto — a lib local do app é a prioridade. Só entram aqui
primitivas sem regra de negócio. Se o kit for extraído depois (§5),
`shared/ui/index.ts` vira fachada do pacote + reexport do que ficar no app.

- **`BottomNav` / `Dock`** (`app/ui` para o wrapper de shell; `Dock` em `shared/ui`): barra inferior flutuante com itens e pill do item ativo; `insets.bottom` no edge-to-edge; `accessibilityRole` de tablist/tab; prop `hidden` para esconder durante overlays.
- **`Screen`** (`shared/ui`): container de tela com padding/safe area e `ScrollView` interno (`keyboardShouldPersistTaps="handled"`); `scroll={false}` para scroll próprio.
- **`Sheet`** (`shared/ui`): bottom sheet via `Modal` + `Animated.Value` (backdrop fade, translateY, `useNativeDriver`), backdrop, `onRequestClose`, safe area inferior, `fullscreen` e `scroll={false}` opcionais; respeita `useReducedMotion` (durações 0).
- **`Button` / `IconButton`**: variantes `primary`/`secondary`/`danger`, alvos ≥44 pt, press feedback via `usePressFeedback`.
- **`Accordion`**: cabeçalho + conteúdo colapsável, chevron animado e `LayoutAnimation`; `expanded`/`onToggle` opcionais.
- **`Icons`**: ícones SVG com props `size`, `color` e `strokeWidth`.
- **`Chip`**: rótulo compacto selecionável; `selected` e `onPress` opcionais.
- **`Card`**: superfície com raio/sombra dos tokens; padding e `onPress` opcionais.
- **`tokens`** (`shared/ui/tokens.ts`): `colors`, `spacing`, `radius`, `fontSize`, `font` e `shadow`, tudo `as const`; nenhum hex solto em telas.
- **`motion`** (`shared/ui/motion.ts`): `useReducedMotion`, `animate`, `usePressFeedback` e durações/curvas únicas (`fast 120`, `base 160`, `slow 220`); `useNativeDriver` em opacidade/transform, `false` em SVG.
- **`DeferredMount`**: reserva `placeholder` com as mesmas dimensões e monta conteúdo caro após `InteractionManager` + `delay`; imediato com motion reduzido.
- **`PageVisibilityProvider`** (`shared/lib/page-visibility.ts`): contexto `usePageVisibility()` para abas montadas com `display: "none"`; overlays só montam quando visíveis.
- **`CachedSvg`** (`shared/ui`): SVG pesado genérico com tokens de cor substituídos; cache LRU (limite 64) por assinatura ordenada `id:cor`, reutiliza o XML quando as cores não mudam.

Listas longas e homogêneas usam `FlatList` com `keyExtractor` estável; nunca
aninhar `FlatList` em `ScrollView` vertical. `SafeAreaProvider` fica no shell.

## 5. Design system nativo (`@mnds/design-system-rn`) — opcional

- **Regra**: `@mnds/design-system-rn` é **opcional**; a extração acontece **somente por solicitação explícita do dev** (ex.: "identifique componentes reutilizáveis para o design system", auditoria periódica). Nunca extraia por conta própria nem no setup inicial — o padrão é manter o kit em `shared/ui`.
- **Se existir**: pacote autocontido fora do repo do app, em `../design-system-rn`, sem git próprio (com `pnpm-lock.yaml`, `.gitignore` de `lib/`/`node_modules/` e README curto); não é workspace/monorepo. Contém só primitivas reutilizáveis (`tokens`, `motion`, `Icons`, `Button`/`IconButton`, `Chip`, `Card`, `Screen`, `Accordion`, `Sheet`, `DeferredMount`, `page-visibility`, `Dock`); nada de tela/domínio.
- **Pacote**: `@mnds/design-system-rn` v0.1.0, `"type": "module"`; exports `main` (`lib/commonjs/index.js`), `module` (`lib/module/index.js`), `types` (`lib/typescript/index.d.ts`) e `react-native: src/index.ts` (Metro transpila o TS); `src/{index,tokens,motion,Icons,Button,IconButton,Chip,Card,Screen,Accordion,Sheet,DeferredMount,page-visibility,Dock}.tsx|ts`; scripts `build` (`bob build`) e `typecheck` (`tsc --noEmit`); bob com source `src` → output `lib` e targets `commonjs`/`module`/`typescript`; `tsconfig.json` estrito; peers `react`, `react-native`, `react-native-safe-area-context`, `react-native-svg`, `expo-linear-gradient`; devDeps `typescript`, `react-native-builder-bob`, `@types/react`.
- **Consumo no app**: `"@mnds/design-system-rn": "file:../design-system-rn"` (pnpm 12 materializa cópia/hardlink em `node_modules/.pnpm`; Metro resolve sem config) e `pnpm-workspace.yaml` sem `packages`. `shared/ui/index.ts` vira fachada (`export * from "@mnds/design-system-rn"` + reexport do domínio do app); `app/ui/BottomNav.tsx` é wrapper fino que passa `items` (`key`/`label`/`icon`) ao `Dock`; a lib nunca importa o app. Mudou a lib → `pnpm build` nela + `pnpm install` no app; ao vivo: `link:../design-system-rn` (symlink) + `metro.config.js` com `getDefaultConfig` e `watchFolders` da pasta irmã (`nodeModulesPaths` se necessário); sem registry: `pnpm pack` + `file:./<pacote>.tgz`.
- **Fluxo de extração (somente quando solicitado)**: (1) auditar candidatos em `shared/ui` sem vocabulário/regra de domínio; (2) mover primitivas ao pacote irmão com tokens/motion/peers e build bob; (3) manter fachada em `shared/ui/index.ts` e reexportar o que fica no app; (4) `pnpm build` + `pnpm install` no app; (5) validar `pnpm exec expo export --platform android`. Não faça disso etapa padrão.

## 6. Persistência

- **`shared/lib/storage.ts`**: contrato `KeyValueStorage`
  (`getItem`/`setItem`/`removeItem?`) e `deviceStorage` = AsyncStorage, para
  permitir storage em memória nos testes.
- **`entities/<domain>/model/store.ts`**:
  - `STORAGE_KEY` própria do app (ex.: `"<appId>.v1"`) — **nunca** reutilize
    a chave do protótipo; instalações do protótipo devem começar vazias.
  - `AppData` com `version` explícita (ex.: `2`).
  - `seedData()` **vazio** (sem item ativo, sem histórico) por padrão.
  - `migrateData(value: unknown): T | null` **aditiva e idempotente**: aceita
    dados de versões anteriores e devolve `null` só quando o payload é
    inutilizável. Distinga `null` explícito (estado válido, ex.:
    `activeItem: null`) de campo ausente/malformado.
  - `loadData`/`saveData` **async**, nunca lançam: falha de leitura cai em
    `seedData()`, falha de escrita mantém o estado em memória.
  - Teste `store.test.ts` com storage em memória cobrindo round-trip, migração
    e seed vazio.

## 7. `ARCHITECTURE.md` (obrigatório e padronizado)

Copie **`references/ARCHITECTURE.md`** (deste diretório da skill) para
**`<repo>/ARCHITECTURE.md`** e substitua apenas `{{APP_NAME}}` (e `{{DATE}}`;
ajuste versões só se a stack diferir do padrão). O recurso é a fonte canônica,
pronto e completo (pt-BR, sem domínio), com: Visão geral, Stack,
Feature-Sliced Design (cita as skills globais `feature-sliced-design` e
`setup-app`), Estrutura de pastas, Kit de UI, Design system (opcional),
Persistência, Gates/qualidade, Armadilhas e Decisões (ADR). **Não reescreva o
documento do zero** nem crie outro template; se uma linha/seção não se aplicar,
remova-a. Mantenha-o atualizado ao mudar estrutura, camadas, kit, persistência
ou decisões.

## 8. Armadilhas conhecidas

- `npx expo ...` falha por causa de `devEngines`: use `pnpm exec expo ...`
  (ou `vp run ...`).
- `createBundleReleaseJsAndAssets` fica `UP-TO-DATE` no Gradle quando só um JSON
  de dados muda: apague os artefatos de bundle antes de `assembleRelease`
  (por isso o script `android:release`).
- `display: "none"` não esconde `Modal`: sem `PageVisibilityProvider` o sheet
  de uma aba oculta continua por cima; animações de saída também não rodam em
  árvore oculta — zere os `Animated.Value` ao desativar a aba.
- Evite `Modal` aninhado/empilhado; use um sheet por nível ou substitua o
  conteúdo do mesmo sheet.
- Teclado dentro do sheet: `KeyboardAvoidingView` (`padding` no iOS, `height`
  no Android) + `ScrollView` próprio (`scroll={false}`) com
  `keyboardShouldPersistTaps="handled"`.
- Edge-to-edge: sempre some `insets.bottom`/`insets.top` em superfícies que
  tocam a borda (docks, barras fixas, conteúdo do sheet).
- Plugin `expo-splash-screen` só entra no build nativo depois de `prebuild`.
- `docs/**` e `prototype*/**` ficam fora do versionamento e do lint/fmt.
- `Intl` pode variar no Hermes (ICU reduzido): use tabelas pt-BR manuais
  (`shared/lib/format-date.ts`) em vez de `toLocaleDateString`.
- Se o design system tiver sido extraído: `file:../design-system-rn` no pnpm 12
  é cópia/hardlink — editar a lib sem `bob build` + `pnpm install` no app não
  reflete; para edição ao vivo use `link:` + `watchFolders` no Metro.

## 9. Checklist final (gates)

- [ ] `pnpm typecheck` (`vp check`) passa sem warnings.
- [ ] `pnpm test` (`vp test`) passa, incluindo testes de `store`/migração.
- [ ] `pnpm verify` (`vp check && vp test`) passa.
- [ ] `pnpm exec expo export --platform android` prova o bundle.
- [ ] Build release (`pnpm run android:release`) instala e abre no device.
- [ ] `ARCHITECTURE.md` copiado de `references/ARCHITECTURE.md` para a raiz,
      com `{{APP_NAME}}` substituído, atualizado e sem reescrita do zero.
- [ ] Kit de UI em `src/shared/ui`; `@mnds/design-system-rn` só existe se foi
      solicitado explicitamente (extração não é etapa padrão).
- [ ] Se o pacote existir/mudou: `pnpm typecheck` + `pnpm build` na lib,
      `pnpm install` no app e novo `expo export`.
- [ ] FSD sem imports para cima/cruzados; cada slice tem `index.ts`.
- [ ] `git status` limpo de `prototype*/`, `docs/`, `android/`, `ios/`, `dist/`.

## 10. Árvore mínima

```
<app>/
  ARCHITECTURE.md              # obrigatório: copiado de references/ARCHITECTURE.md
  app.json
  index.ts
  package.json
  pnpm-workspace.yaml          # sem packages
  tsconfig.json
  vite.config.mts
  .node-version
  .gitignore
  assets/
  src/
    app/
      App.tsx
      model/navigation.ts
      ui/BottomNav.tsx         # wrapper do Dock/navbar do app
    pages/
      <screen>/
        index.ts
        ui/<ScreenName>Screen.tsx
    features/
    entities/
      <domain>/
        index.ts
        data/*.json
        model/store.ts
        model/store.test.ts
    shared/
      ui/index.ts              # kit do app / fachada se extraído
      ui/tokens.ts
      ui/motion.ts
      ui/Screen.tsx
      ui/Sheet.tsx
      ui/DeferredMount.tsx
      ui/CachedSvg.tsx
      ui/Dock.tsx
      lib/storage.ts
      lib/page-visibility.ts
      lib/format-date.ts

../design-system-rn/           # OPCIONAL: só se extraído sob solicitação
  package.json
  tsconfig.json
  src/                         # primitivas reutilizáveis (sem domínio)
  lib/                         # gerado por bob build
```
