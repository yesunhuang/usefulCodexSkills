---
name: codex-use-gemini
description: Delegate bounded text or code review to an explicitly verified Gemini model through the official Antigravity CLI, or launch a new independent Gemini CLI collaborator in a WatchDog-style project. Keeps native execution, Git role claims and operational enrollment distinct.
---

# Codex use Gemini

Codex owns scope, architecture, permissions, integration and verification. Use
the official native CLI and the user's existing eligible account. This skill
contains no account access, installed CLI, model entitlement or project authority.

## Choose the workflow

| Intended outcome | Read and do |
| --- | --- |
| Bounded review, analysis or returned code from approved inline context | [Delegation contract](references/delegation.md); use the offline planner/parser and, after actual authorization and local verification, the separate live runner. |
| A genuinely new Gemini CLI session joins a project as its own collaborator | [New-session onboarding](references/new-session.md); use the live project contract and the sibling [codex-with-watchdog](../codex-with-watchdog/SKILL.md) for repository coordination. The text-only runner cannot perform this workflow. |
| An existing session returns | Verify its full native identity and retained role/mapping; resume it. Do not manufacture a new role, session or enrollment. |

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

Before saying a new collaborator is **managed**, verify its own Git claim,
separate supported operational binding/native coding acceptance, exact authorized
route, unique Hello and one benign same-session round trip. Report each pending
layer honestly. CLI completion is never original VS Code GUI attachment.
