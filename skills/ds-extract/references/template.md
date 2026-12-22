---
implemented: false
implemented_at: null
---

# Revisão — extração para `@mnds/design-system-rn` (<slug>)

- **Timestamp**: <YYYY-MM-DD-HHmm>
- **Comando**: `/ds-extract` <$ARGUMENTS ou "sem argumento (varredura)">
- **Projeto**: <nome do app no package.json>
- **Design system**: <DS_DIR do package.json>
- **Escopo**: <argumento apontado | varredura de src/ com prioridade em shared/ui, features/*/ui, pages/*/ui, app/ui>

<!--
Instruções de preenchimento:
- Um bloco `## <NomeProposto>` por componente candidato (sem argumento: TODOS os candidatos, sem top-N).
- Topo: nome + imagem (só se houver Storybook; senão omitir) + 1–3 linhas de resumo do que será o componente no DS.
- Detalhes dentro de `<details><summary>Detalhes</summary>` ...
- Preencher todas as subseções com paths e linhas (`arquivo:linha`).
-->

## <NomeProposto>

<!-- Opcional: só quando houver Storybook no projeto. Ex.: -->
![<NomeProposto>](<caminho ou url do screenshot>)

<1–3 linhas: o que será o componente no DS, para que serve, e se é novo/unificação/remoção de duplicata.>

<details>
<summary>Detalhes</summary>

### Origem
- `src/.../<Arquivo>.tsx:10-42` — <descrição curta>
- <arquivos relacionados/helpers>

### API proposta
- **Nome**: `<NomeProposto>`
- **Props**: `<NomeProposto>Props` — `prop: tipo` (comentário curto)
- **Variantes**: <variantes/estados, ex.: variant "primary" | "secondary">
- **Exports**: `export * from "./<NomeProposto>"`

```tsx
// Assinatura proposta (esboço)
export type <NomeProposto>Props = {
  // ...
};
```

### Consumidores e duplicatas a refatorar
- `src/.../<Arquivo>.tsx:linhas` — <como usa / duplicata a substituir>
- <outros arquivos/consumidores>

### Tokens e estilos envolvidos
- Tokens: `colors.*`, `spacing.*`, `radius.*`, `fontSize.*`, `font.*`, `shadow.*` (…) — <se precisar de token novo, explicar>
- `StyleSheet.create` / padrões: <resumo>

### Riscos e impacto
- <API/uso atual, comportamento, acessibilidade, gesto/animação>
- <impacto em outros apps que consomem o DS, ex.: my-health-app>
- <necessidade de teste de lógica pura / Vitest no DS>

### Critérios de verificação
- [ ] `pnpm build` em `<DS_DIR>` sem erros
- [ ] `pnpm install` no app resolve o DS local
- [ ] `pnpm verify` (`vp check && vp test`) no app passa
- [ ] Nenhum consumidor restante do arquivo/estilos duplicados
- [ ] <critério específico do componente (acessibilidade, variante, etc.)>

</details>

<!-- Repita o bloco acima para cada candidato. -->

## Pendências / perguntas em aberto

- <dúvidas de API, escopo, token, impacto em outro app; ou "Nenhuma.">

## Como aprovar

Responda **"aprovado"** (ou "pode executar") para executar todos os
componentes acima. Para ajustar antes de aprovar, peça as mudanças (API, escopo,
nomes, remover/incluir componente); o markdown será editado e reaberto.
Aprovação parcial: liste os componentes aprovados; o restante fica pendente.
