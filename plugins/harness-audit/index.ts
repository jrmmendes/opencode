import { Plugin } from "@opencode/plugin"
import { spawn } from "node:child_process"
import os from "node:os"
import path from "node:path"

// Closes the **deterministic** half of the audit loop without asking an agent
// to remember: on `session.idle` it resolves the root session and runs
// skills/feedback/scripts/audit.py for that root. `audit.py` is idempotent per
// root (last_seq cursor), so child idles do not duplicate work.
//
// The **agentic** half (choice of a single system_fix, learning candidate) is
// always the `audit` subagent, invoked by `/audit` through the orchestrator.
// The V2 plugin context exposes no documented `subagent` launcher; it can only
// create a linked child session and prompt it, which would spend an LLM turn on
// every idle and recurse into itself (the audit child also goes idle). This
// plugin deliberately does not do that.
//
// The work lives in audit.py (deterministic, testable); this plugin only fires
// it and never blocks or throws.

const CONFIG_HOME = process.env.OPENCODE_CONFIG_DIR
  ? path.dirname(process.env.OPENCODE_CONFIG_DIR)
  : path.join(os.homedir(), ".config", "opencode")
const AUDIT = path.join(CONFIG_HOME, "skills", "feedback", "scripts", "audit.py")
const AUDIT_AGENT = "audit"
const TIMEOUT_MS = 15_000
const MIN_GAP_MS = 15_000

export default Plugin.define({
  id: "harness-audit",
  async setup(ctx) {
    const inflight = new Set<string>()
    const lastRun = new Map<string, number>()

    // Walk parentID up to the root. Returns null for an audit session (avoids
    // the classifier auditing the audit itself) and for missing sessions.
    const rootOf = async (sessionID: string) => {
      const seen = new Set<string>()
      let current = sessionID
      let meta: any = null
      while (current && !seen.has(current)) {
        seen.add(current)
        try {
          meta = await ctx.session.get({ sessionID: current })
        } catch {
          return null
        }
        if (!meta) return null
        if (meta.agent === AUDIT_AGENT) return null
        if (!meta.parentID) return meta
        current = meta.parentID
      }
      return meta
    }

    const audit = async (sessionID: string) => {
      const root = await rootOf(sessionID)
      if (!root?.id || root.agent === AUDIT_AGENT) return
      const rootID: string = root.id
      const directory: string = root.directory ?? ""
      if (!directory) return

      const now = Date.now()
      if (inflight.has(rootID)) return
      if (now - (lastRun.get(rootID) ?? 0) < MIN_GAP_MS) return
      lastRun.set(rootID, now)
      inflight.add(rootID)

      try {
        const child = spawn(
          "python3",
          [AUDIT, "--session", rootID, "--home", path.join(directory, ".feedbacks"), "--quiet"],
          { cwd: directory, detached: true, stdio: "ignore" },
        )
        child.on("error", () => inflight.delete(rootID))
        child.on("exit", () => inflight.delete(rootID))
        child.unref()
        setTimeout(() => {
          try {
            child.kill("SIGKILL")
          } catch {}
          inflight.delete(rootID)
        }, TIMEOUT_MS).unref?.()
      } catch {
        inflight.delete(rootID)
      }
    }

    const idOf = (event: any) =>
      event?.properties?.sessionID ?? event?.sessionID ?? event?.session?.id ?? event?.data?.sessionID

    const controller = new AbortController()
    console.info("[harness-audit] subscribed to session.idle (root-scoped)")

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
