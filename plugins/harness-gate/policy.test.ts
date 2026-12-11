import { test } from "node:test"
import assert from "node:assert/strict"
import {
  isPrimingAgent,
  markPrimed,
  newState,
  primingDenial,
  primingGate,
  readDenial,
  readGate,
  readPath,
  recordLocal,
  recordRead,
  PRIMING_AGENT,
  PRIMING_BUDGET,
  UNCHANGED_READ_BUDGET,
} from "./policy.ts"

test("permite o orçamento de priming e nega a chamada seguinte", () => {
  const state = newState()
  for (let i = 0; i < PRIMING_BUDGET; i++) {
    assert.equal(primingDenial(state, "read"), null)
    recordLocal(state, "read")
  }
  assert.match(primingDenial(state, "read") ?? "", /^no-priming:/)
})

test("question e edit não consomem o orçamento de priming", () => {
  const state = newState()
  for (let i = 0; i < PRIMING_BUDGET + 2; i++) {
    assert.equal(primingDenial(state, "question"), null)
    recordLocal(state, "question")
    assert.equal(primingDenial(state, "edit"), null)
    recordLocal(state, "edit")
  }
  assert.equal(primingDenial(state, "read"), null)
})

test("subagent marca priming e libera chamadas locais", () => {
  const state = newState()
  for (let i = 0; i < PRIMING_BUDGET; i++) recordLocal(state, "shell")
  assert.ok(primingDenial(state, "shell"))
  markPrimed(state)
  assert.equal(primingDenial(state, "shell"), null)
})

test("priming vale só para o orchestrator", () => {
  assert.equal(isPrimingAgent(PRIMING_AGENT), true)
  for (const agent of ["harness", "explore", "build", "audit", "ask", undefined]) {
    assert.equal(isPrimingAgent(agent), false)
  }

  const state = newState()
  for (let i = 0; i < PRIMING_BUDGET + 2; i++) {
    assert.equal(primingGate(state, "explore", "read"), null)
  }
  for (let i = 0; i < PRIMING_BUDGET; i++) {
    assert.equal(primingGate(state, PRIMING_AGENT, "read"), null)
  }
  assert.match(primingGate(state, PRIMING_AGENT, "read") ?? "", /^no-priming:/)
})

test("nega a leitura repetida de arquivo inalterado", () => {
  const state = newState()
  const fp = { mtimeMs: 1000, size: 42 }
  for (let i = 0; i < UNCHANGED_READ_BUDGET; i++) {
    assert.equal(readDenial(state, "/a.md", fp), null)
    recordRead(state, "/a.md", fp)
  }
  assert.match(readDenial(state, "/a.md", fp) ?? "", /^repeat-read:/)
})

test("subagente que relê o mesmo arquivo 3x é negado", () => {
  const state = newState()
  const fp = { mtimeMs: 1000, size: 42 }
  for (let i = 0; i < UNCHANGED_READ_BUDGET; i++) {
    assert.equal(readGate(state, "/plans/x.md", fp), null)
  }
  assert.match(readGate(state, "/plans/x.md", fp) ?? "", /^repeat-read:/)
})

test("mudança de mtime ou tamanho reabre a leitura", () => {
  const state = newState()
  const fp = { mtimeMs: 1000, size: 42 }
  for (let i = 0; i < UNCHANGED_READ_BUDGET + 1; i++) recordRead(state, "/a.md", fp)
  assert.ok(readDenial(state, "/a.md", fp))
  assert.equal(readDenial(state, "/a.md", { mtimeMs: 1001, size: 42 }), null)
  recordRead(state, "/a.md", { mtimeMs: 1001, size: 42 })
  assert.equal(readDenial(state, "/a.md", { mtimeMs: 1001, size: 43 }), null)

  // arquivo alterado libera também a leitura gated
  assert.equal(readGate(state, "/a.md", { mtimeMs: 1002, size: 43 }), null)
})

test("extrai o path das formas aceitas pelo read", () => {
  assert.equal(readPath({ filePath: "/a.md" }), "/a.md")
  assert.equal(readPath({ path: "b.md" }), "b.md")
  assert.equal(readPath({ file: "c.md" }), "c.md")
  assert.equal(readPath({}), undefined)
  assert.equal(readPath(null), undefined)
})
