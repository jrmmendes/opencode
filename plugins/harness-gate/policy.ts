// Deterministic policy for the harness gate.
// Keep this file free of I/O so it can be tested directly with `node --test`.
//
// Two independent policies:
//  - priming: only the orchestrator, limited local calls before the first subagent
//  - repeat-read: every agent, the same unchanged file read over and over

export const PRIMING_AGENT = "orchestrator"
export const PRIMING_BUDGET = 3
export const UNCHANGED_READ_BUDGET = 2

export const LOCAL_TOOLS = new Set(["read", "glob", "grep", "shell", "webfetch", "websearch", "execute"])

export type ReadMark = {
  mtimeMs: number
  size: number
  count: number
}

export type SessionState = {
  primed: boolean
  local: number
  reads: Map<string, ReadMark>
}

export function newState(): SessionState {
  return { primed: false, local: 0, reads: new Map() }
}

export function isPrimingAgent(agent: string | undefined): boolean {
  return agent === PRIMING_AGENT
}

// Returns a reason to deny the call, or null to allow it.
export function primingDenial(state: SessionState, tool: string): string | null {
  if (state.primed) return null
  if (!LOCAL_TOOLS.has(tool)) return null
  if (state.local < PRIMING_BUDGET) return null
  return (
    `no-priming: ${state.local} chamadas locais antes de qualquer subagente. ` +
    "Despache um subagente (explore/researcher) e continue a partir da síntese."
  )
}

export function recordLocal(state: SessionState, tool: string): void {
  if (!state.primed && LOCAL_TOOLS.has(tool)) state.local++
}

export function markPrimed(state: SessionState): void {
  state.primed = true
}

// Priming applies to the orchestrator only; every other agent skips it.
export function primingGate(state: SessionState, agent: string | undefined, tool: string): string | null {
  if (!isPrimingAgent(agent)) return null
  const denial = primingDenial(state, tool)
  if (denial) return denial
  recordLocal(state, tool)
  return null
}

// Returns a reason to deny the read, or null to allow it.
export function readDenial(state: SessionState, key: string, fingerprint: { mtimeMs: number; size: number }): string | null {
  const mark = state.reads.get(key)
  if (!mark) return null
  if (mark.mtimeMs !== fingerprint.mtimeMs || mark.size !== fingerprint.size) return null
  if (mark.count < UNCHANGED_READ_BUDGET) return null
  return `repeat-read: ${key} já foi lido ${mark.count}x sem alteração. Use o conteúdo já lido ou delegue a leitura.`
}

export function recordRead(
  state: SessionState,
  key: string,
  fingerprint: { mtimeMs: number; size: number },
): void {
  const mark = state.reads.get(key)
  if (mark && mark.mtimeMs === fingerprint.mtimeMs && mark.size === fingerprint.size) {
    state.reads.set(key, { ...mark, count: mark.count + 1 })
    return
  }
  state.reads.set(key, { ...fingerprint, count: 1 })
}

// Deny-and-record in one step so the gate stays agent-agnostic.
export function readGate(
  state: SessionState,
  key: string,
  fingerprint: { mtimeMs: number; size: number },
): string | null {
  const denial = readDenial(state, key, fingerprint)
  if (denial) return denial
  recordRead(state, key, fingerprint)
  return null
}

export function readPath(input: unknown): string | undefined {
  if (!input || typeof input !== "object") return undefined
  const record = input as Record<string, unknown>
  for (const key of ["filePath", "path", "file"]) {
    const value = record[key]
    if (typeof value === "string" && value.length > 0) return value
  }
  return undefined
}
