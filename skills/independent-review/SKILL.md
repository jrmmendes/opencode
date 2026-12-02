---
name: independent-review
description: Protocolo de revisão em que verificador, revisor e provador leem o artefato a frio, sem as instruções do writer. Use quando um draft, plano, relatório ou PR precisa de leitura independente antes de entregar, ou quando pedirem "revisar sem o autor", "checar os números", "auditoria independente".
---

# Independent review — dois leem, um reexecuta

Independência não é declarada, é operacional: quem revisa **não recebe** as
instruções, o plano nem o raciocínio de quem escreveu. Só o artefato e as
fontes. Se o revisor compartilha o prompt do writer, ele reescreve em vez de
revisar.

## Papéis e permissões

| Papel | Agente | Escreve | Recebe | Produz |
| --- | --- | --- | --- | --- |
| Writer | `writer` / lead | o artefato | notas de pesquisa | `<slug>/draft.md` |
| Verificador | `verifier` | só `*.verifier.md` | draft + fontes | `<slug>/draft.verifier.md` + trailer `## Removed` |
| Revisor | `reviewer` | nada | `draft.verifier.md` | achados no retorno (FATAL/MAJOR/MINOR) |
| Provador | `prover` | nada | claims quantitativas | `proof.md` (comando + exit code) |

Nenhum deles tem `edit: allow *` nem `shell: ask` (exceto o `prover`, que só
executa e não escreve). O `draft` só muda pela mão do writer/lead.

## Template de dispatch (copie, não parafraseie)

Verificador:

```
subagent({ agent: "verifier",
  prompt: "Verifique <slug>/draft.md usando as fontes em <slug>/notes/ e <urls>.
           Escreva SOMENTE <slug>/draft.verifier.md (patch com citações) e liste
           o que removeu em '## Removed'. Não edite o draft." })
```

Revisor (depois que o `.verifier.md` existe):

```
subagent({ agent: "reviewer",
  prompt: "Leia a frio <slug>/draft.verifier.md. Classifique FATAL/MAJOR/MINOR
           com evidência e localização. Não reescreva o texto." })
```

Provador (claims numéricas):

```
subagent({ agent: "prover",
  prompt: "Reexecute estas claims de <slug>/draft.verifier.md:
           <lista>. Para cada uma: comando, exit code, verdict
           (REPRODUCED|CONTRADICTED|NO-COMMAND|BLOCKED)." })
```

## Regras

- **Nunca** passe o prompt do writer, o plano ou histórico de conversa a um
  revisor. Passe paths e o formato de retorno.
- Ordem fixa: writer → verifier → reviewer → prover. Verifier e reviewer não
  rodam em paralelo (o reviewer precisa do patch).
- Dois revisores independentes quando o artefato sustenta uma decisão; um
  terceiro (`prover`) para cada claim quantitativa.
- FATAL → writer corrige e o ciclo roda de novo. MAJOR → registrar em Open
  Questions. MINOR → aceitar.
- Se `prover` devolver `CONTRADICTED`, o número sai do artefato ou vira TODO.
- Se um papel não existir no ambiente, registre `BLOCKED` — não substitua por
  auto-review do writer.
