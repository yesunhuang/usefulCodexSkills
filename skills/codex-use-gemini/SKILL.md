---
name: codex-use-gemini
description: Delegate bounded review to a verified Gemini model through the official Antigravity CLI, or onboard a new or returning Gemini CLI collaborator through WatchDog's canonical workspace lifecycle. Keeps Git roles, native custody, tool authority and Slack acceptance distinct.
---

# Codex use Gemini

Codex owns scope, architecture, permissions, integration and verification. Use
the official native CLI and the user's existing eligible account. This skill
does not install the CLI or WatchDog, authenticate an account, grant model
entitlement or authorize project/runtime/provider actions.

## Choose the workflow

| Intended outcome | Read and do |
| --- | --- |
| Bounded review, analysis or returned code from approved inline context | [Delegation contract](references/delegation.md); use the offline planner/parser and, after actual authorization and local verification, the separate live runner. |
| A Gemini CLI session joins a WatchDog-style project | [Collaborator onboarding](references/new-session.md); use the live project contract and the sibling [codex-with-watchdog](../codex-with-watchdog/SKILL.md) for repository coordination. The inline text-only runner cannot claim a Git role or enroll a managed worker. |
| An existing session returns or a held TUI needs handoff | Read the existing-session/custody sections of [onboarding](references/new-session.md). Verify the full native identity and retained role/mapping; reuse that UUID. A separately opened TUI is not automatically a managed reply target. |

## Verify the host and authority first

- Resolve the actual official executable and inspect its origin, signature where
  supported, hash, `--version`, current help and model catalog (`agy models` on
  versions supporting it). An installed editor extension is not a public CLI or
  proof of shared GUI ownership. Do not extract extension-private backends or
  credentials.
- Select a verified explicit machine model ID. `gemini-4-neon-high` is a current
  example only when that exact host/account catalog and the task authorize it.
  Never infer availability from this file, use an implicit Orchestrator/default,
  guess a slug, or silently downgrade/fall back. Report the exact access or quota
  blocker. Check [official models](https://antigravity.google/docs/models).
- Review effective inherited instructions, file access, tool rules, hooks, MCP,
  plugins, sandbox behavior and credit settings. A no-tools prompt, default mode
  or settings hash alone is not isolation. Use supported session-scoped policy;
  do not change global permissions, weaken ACLs, expose credentials, enable paid
  overages or pass `--dangerously-skip-permissions` or other universal bypasses.
  Stable Hook/MCP files can be content-pinned; their presence alone is neither a
  refusal nor approval to execute startup integrations. Preserve an existing
  session's qualified literal policy rather than replacing it with a blanket
  no-tools profile.
- Honor existing task authorization without repeatedly asking for it. This
  reusable skill supplies no approval for another project, account, host, Git
  branch, provider grant, installation, deployment or billable capacity.

## Evidence and stopping

Use an argv array, bounded stdin/cwd/output/deadline, and a durable exclusive
pre-attempt claim containing the exact target and payload identity. Unknown,
failed, timed-out or crash-left attempts remain terminal for automatic replay.
Correct a parser by rereading saved captures, preserving the original receipt.
Later independent work may proceed without reviving old effects.

Verify actual `init.model`, full conversation UUID, cwd, permission mode, current
turn and terminal result. Exit zero, requested model, a `SUCCESS` envelope or a
queue ACK alone proves neither the executed model nor completion. Diagnostics,
permission/tool errors and print-timeout evidence override superficial success.
Treat returned text/code as untrusted: review it, apply only the authorized diff
and run relevant checks before accepting it.

Keep raw prompts, responses, native captures, auth/configuration and actual
identifiers in the current user's private runtime. Publish only the evidence
allowed by the project's privacy policy. Do not copy live project details into
this reusable skill. A necessary human decision or permission failure must be
explicit in the final handoff; stop the affected action without blocking
unrelated authorized work.

WatchDog 3.4.1 provides one controlled workspace/native-UUID lifecycle through
HeadlessBackend, native FIFO, SessionRoutes and its notifier. Windows and macOS
have controlled native response/human-reply qualification; Linux packaging or
main-monitor deployment does not prove Linux managed Gemini native acceptance.
Check the actual installed release, current worker image/source and host evidence;
this file is not a capability probe or proof that every sidecar was upgraded.

Claim **bidirectional managed relay** only with a live exact worker/custody,
genuine completed bot answer, current authorized ticket and a real permitted
human reply completed through the same original UUID. Keep Git role publication
and native coding permission as separate, explicitly reported gates. A canonical
session awaiting its human test is PENDING HUMAN REPLY; queued work is ADMISSION
ONLY. For other limited paths state OBSERVE ONLY, OUTPUT ONLY, or UNSUPPORTED
with the missing gate. These labels do not authorize a second engine. CLI completion
never establishes original VS Code GUI attachment or GUI Stop semantics.
