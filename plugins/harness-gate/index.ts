import { Plugin } from "@opencode/plugin"
import { stat } from "node:fs/promises"
import path from "node:path"
import {
  isPrimingAgent,
  markPrimed,
  newState,
  primingGate,
  readGate,
  readPath,
  type SessionState,
} from "./policy"

// Mechanical gate for the failure modes measured by the audit:
//  - no-priming: too many local calls before the first subagent (orchestrator only)
//  - repeat-read: the same unchanged file read again and again (every agent)
// Only `execute.before` may reject a call, and a rejection fails that call alone.

export default Plugin.define({
  id: "harness-gate",
  async setup(ctx) {
    const states = new Map<string, SessionState>()
    const dirs = new Map<string, string>()

    const stateOf = (sessionID: string) => {
      let state = states.get(sessionID)
      if (!state) {
        state = newState()
        states.set(sessionID, state)
      }
      return state
    }

    const directoryOf = async (sessionID: string) => {
      const cached = dirs.get(sessionID)
      if (cached) return cached
      const session = await ctx.session.get({ sessionID })
      const directory = session?.directory ?? ""
      if (directory) dirs.set(sessionID, directory)
      return directory
    }

    const hook = await ctx.tool.hook("execute.before", async (event) => {
      const state = stateOf(event.sessionID)

      if (event.tool === "subagent") {
        if (isPrimingAgent(event.agent)) markPrimed(state)
        return
      }

      const primed = primingGate(state, event.agent, event.tool)
      if (primed) throw new Error(primed)

      if (event.tool !== "read") return
      const requested = readPath(event.input)
      if (!requested) return

      const directory = await directoryOf(event.sessionID).catch(() => "")
      const absolute = path.isAbsolute(requested) ? requested : path.resolve(directory || ".", requested)
      let fingerprint: { mtimeMs: number; size: number }
      try {
        const info = await stat(absolute)
        fingerprint = { mtimeMs: info.mtimeMs, size: info.size }
      } catch {
        return
      }

      const repeat = readGate(state, absolute, fingerprint)
      if (repeat) throw new Error(repeat)
    })

    const controller = new AbortController()
    void (async () => {
      try {
        for await (const event of ctx.event.subscribe({ types: ["session.idle"], signal: controller.signal } as any)) {
          const sessionID = (event as any)?.properties?.sessionID ?? (event as any)?.sessionID
          if (!sessionID) continue
          states.delete(sessionID)
          dirs.delete(sessionID)
        }
      } catch {
        // stream closed; cleanup below aborts it
      }
    })()

    return async () => {
      controller.abort()
      try {
        await (hook as any)?.dispose?.()
      } catch {}
    }
  },
})
