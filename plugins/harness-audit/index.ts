import { Plugin } from "@opencode/plugin"
import { spawn } from "node:child_process"
import os from "node:os"
import path from "node:path"

// Closes the audit loop without asking an agent to remember.
// Trigger: `session.idle` (server-wide) — the moment a run finishes. A prompt
// hook is kept as a fallback for locations where events are not delivered.
// The work lives in skills/feedback/scripts/audit.py (deterministic, testable);
// this plugin only fires it and never blocks or throws.

const CONFIG_HOME = process.env.OPENCODE_CONFIG_DIR
  ? path.dirname(process.env.OPENCODE_CONFIG_DIR)
  : path.join(os.homedir(), ".config", "opencode")
const AUDIT = path.join(CONFIG_HOME, "skills", "feedback", "scripts", "audit.py")
const TIMEOUT_MS = 15_000
const MIN_GAP_MS = 15_000

export default Plugin.define({
  id: "harness-audit",
  async setup(ctx) {
    const inflight = new Set<string>()
    const lastRun = new Map<string, number>()

    const audit = async (sessionID: string) => {
      const now = Date.now()
      if (!sessionID || inflight.has(sessionID)) return
      if (now - (lastRun.get(sessionID) ?? 0) < MIN_GAP_MS) return
      lastRun.set(sessionID, now)

      let directory = ""
      try {
        const session = await ctx.session.get({ sessionID })
        directory = session?.directory ?? ""
      } catch {
        return
      }
      if (!directory) return

      inflight.add(sessionID)
      try {
        const child = spawn(
          "python3",
          [AUDIT, "--session", sessionID, "--home", path.join(directory, ".feedbacks"), "--quiet"],
          { cwd: directory, detached: true, stdio: "ignore" },
        )
        child.on("error", () => inflight.delete(sessionID))
        child.on("exit", () => inflight.delete(sessionID))
        child.unref()
        setTimeout(() => {
          try {
            child.kill("SIGKILL")
          } catch {}
          inflight.delete(sessionID)
        }, TIMEOUT_MS).unref?.()
      } catch {
        inflight.delete(sessionID)
      }
    }

    const idOf = (event: any) =>
      event?.properties?.sessionID ?? event?.sessionID ?? event?.session?.id ?? event?.data?.sessionID

    const controller = new AbortController()
    console.info("[harness-audit] subscribed to session.idle")

    let warnedShape = false
    const pump = async () => {
      try {
        for await (const event of ctx.event.subscribe({
          types: ["session.idle"],
          signal: controller.signal,
        } as any)) {
          const sessionID = idOf(event)
          if (sessionID) void audit(sessionID)
          else if (!warnedShape) {
            warnedShape = true
            console.warn("[harness-audit] session.idle without sessionID:", JSON.stringify(event).slice(0, 200))
          }
        }
      } catch (err) {
        if (!controller.signal.aborted) console.warn("[harness-audit] event stream ended:", String(err))
      }
    }
    void pump()

    // fallback: prompt admission, if this location delivers it
    const registration = await ctx.session.hook("prompt", (event: any) => {
      const sessionID = idOf(event)
      if (sessionID) void audit(sessionID)
    })

    return async () => {
      controller.abort()
      try {
        await (registration as any)?.dispose?.()
      } catch {}
    }
  },
})
