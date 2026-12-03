import { Plugin } from "@opencode/plugin"
import { spawn } from "node:child_process"
import os from "node:os"
import path from "node:path"

// Closes the audit loop without asking an agent to remember:
// on every admitted prompt, audit the *previous* run of that session tree.
// The work itself lives in skills/feedback/scripts/audit.py (deterministic,
// testable); this plugin only fires it and never blocks or throws.

const CONFIG_HOME = process.env.OPENCODE_CONFIG_DIR
  ? path.dirname(process.env.OPENCODE_CONFIG_DIR)
  : path.join(os.homedir(), ".config", "opencode")
const AUDIT = path.join(CONFIG_HOME, "skills", "feedback", "scripts", "audit.py")
const TIMEOUT_MS = 15_000
const MIN_GAP_MS = 20_000

export default Plugin.define({
  id: "harness-audit",
  async setup(ctx) {
    const inflight = new Set<string>()
    const lastRun = new Map<string, number>()

    const audit = async (sessionID: string) => {
      const now = Date.now()
      if (inflight.has(sessionID)) return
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

    let warned = false
    const registration = await ctx.session.hook("prompt", (event: any) => {
      const sessionID = event?.sessionID ?? event?.session?.id
      if (!sessionID) {
        if (!warned) {
          warned = true
          console.warn("[harness-audit] prompt hook without sessionID; audit disabled for this event")
        }
        return
      }
      void audit(sessionID)
    })

    return async () => {
      try {
        await (registration as any)?.dispose?.()
      } catch {}
    }
  },
})
