---
description: Extrai componentes locais de app React Native + FSD para o design system `@mnds/design-system-rn` (com markdown de revisão, preview, aprovação, extração, refatoração e gates).
---
Use a skill `ds-extract` para esta tarefa.

Alvo opcional (arquivo/componente; se vazio, faça varredura de `src/`): $ARGUMENTS

Procedimento:
1. Carregue a skill `ds-extract` e valide os pré-requisitos: app RN+FSD com
   `@mnds/design-system-rn` no `package.json` e localize o `DS_DIR`.
2. Execute a detecção (alvo do argumento ou varredura completa de `src/` sem
   corte/top-N), registrando origem, evidência, equivalente no DS, API
   preliminar, tokens, riscos e critérios de verificação.
3. Gere o markdown de revisão com `references/template.md` em
   `.plans/<YYYY-MM-DD-HHmm>-ds-extract-<slug>.md` (timestamp via `date +%Y-%m-%d-%H%M`, sem sobrescrever; frontmatter `implemented: false` / `implemented_at: null`), abra com `MDPreview` e **encerre o turno** — não use `question` para aprovação.
4. Na mensagem seguinte: ajuste o mesmo markdown se pedido; só com aprovação
   explícita extraia para o DS, refatore o app, remova duplicatas, rode
   `pnpm build` no DS + `pnpm install` + `pnpm verify` no app e registre a
   seção **Resultado** no markdown (sem marcar `implemented: true`).
5. Siga `references/conventions.md`; falhas estruturais devem parar e ser
   reportadas com evidência; impacto em `my-health-app` apenas reportar.
