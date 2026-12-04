---
name: codex-with-watchdog
description: Bootstrap a new Git repository for WatchDog-style Codex collaboration or onboard another Codex session into an existing project. Use when asked to create AGENTS.md, claim the next free agent position, write a first checkpoint, set up Git Markdown handoffs, or join an existing multi-agent WatchDog workflow. Keeps role claims, Git publication, runtime enrollment and messaging authorization distinct.
---

# Codex with WatchDog

This skill **sets up or joins the repository-side coordination workflow**. WatchDog is an observer/relay; native Codex sessions own edits, Git operations and their own progress reports. The skill does **not** install a daemon, authenticate a provider, grant Slack permissions, or prove that a native session is being monitored.

Use the project's current instructions as the source of truth. Never copy permissions, role assignments, URLs, session identifiers or infrastructure assumptions from another project. The packaged templates are **generic starting points, not an existing project's live registry**.

For an independent Gemini/Antigravity CLI collaborator, use the sibling [codex-use-gemini](../codex-use-gemini/SKILL.md) for native model, permissions, identity and enrollment checks; keep this skill's repository coordination procedure.

## Select the correct path

| Situation | Action |
| --- | --- |
| New Git repo, no `AGENTS.md` | Scaffold the starter contract; customize its policy; publish the first genuine role claim and report. |
| Existing repo with `AGENTS.md` | Read its current rules, fetch canonical Git state, inspect real role evidence, and join **without** replacing `AGENTS.md`. |
| Existing repo without `AGENTS.md` | Inspect existing instructions and reports; obtain manager authorization before introducing a new root contract. Do not assume the repo is empty. |
| Existing agent/session reconnect | Verify its native identity and retained role; **resume**, do not claim a second position or create a replacement session. |

An optional standard-library scaffold helper is included. From this skill's directory:

```text
python scripts/bootstrap.py inspect --repo /path/to/project
python scripts/bootstrap.py init --repo /path/to/new-git-repo
python scripts/bootstrap.py init --repo /path/to/new-git-repo --apply
```

`inspect` and `init` without `--apply` are read-only. The applied `init` creates only `AGENTS.md` and `doc/Progress/README.md` if **both targets are absent**; it never claims an identity, makes Git commits, starts WatchDog, edits credentials, or overwrites project files. For an existing project, use `inspect` and follow its original rules manually. A Git root/remote must be independently verified before publishing.

## New repository: establish a durable contract

1. Identify the actual repository root, canonical coordination branch and remote. If not yet a Git repository, request/perform an explicitly authorized `git init` or clone; do not invent a remote or call a local commit a published claim.
2. Review `assets/AGENTS.new-project.md`. Apply the scaffold only if there is **no existing contract**. Replace placeholders (project name, default branch/manager, exceptions) with real project-specific policy. If a rule is not decided, leave it visibly pending rather than silently importing another repository's privileges.
3. The starter contract includes roles, first-free claiming, Git publication and conflict authority, branch isolation, a two-hour **configurable** checkpoint interval, report format, durable `## comment` handoffs, safety and WatchDog boundaries. These are defaults, **not rules imposed over an existing project**.
4. Commit/push the customized starter contract using authorized credentials and a non-force update. A local file is not an active team contract until the intended canonical remote contains the commit.
5. Then onboard the first Codex via the claim procedure below. A clean `AGENTS.md` scaffold or `AVAILABLE` example row does not constitute a claim.

## Existing repository: inspect before joining

1. Read root `AGENTS.md`, any relevant nested instructions, current continuation prompts **only when authorized by that repo**, the latest applicable `doc/Progress/` reports and their `## comment` sections. Check current task assignments, active branches/worktrees and who may integrate.
2. Read `git status --short --branch`, current branch, root and upstream. Preserve all uncommitted or untracked work. Under the project's authorization, fetch the canonical remote and synchronize **non-destructively** (`git fetch`, then `git merge --ff-only` where valid). A dirty checkout, divergent history or missing permission is a blocker for that operation, not permission to reset, force push, overwrite another worktree, or silently stash changes.
3. Determine the live role state from **the project's authoritative claims plus published progress**, not from an example registry or a stale `AVAILABLE` table. Offline or idle agents keep their roles unless an authorized manager retires/reassigns them. Separate projects have separate role namespaces.
4. If this is the same native session returning to a project, resume its existing role; confirm session/workspace identity instead of claiming again. If this is a new session, pick the first genuinely available position under the current contract.

## Claim the first free position (new session)

1. Recheck canonical remote state immediately before the claim; identify the alphabetically first *actually unclaimed* position. If a role table is authoritative, update only its selected row; if the repo instead uses reports as authority, follow that mechanism. Never rewrite a manager's or another agent's claim.
2. Author an **honest first checkpoint** from `assets/FIRST_CHECKPOINT.template.md`, naming the candidate position, exact authorized work scope, repository/branch, and actual native session evidence where permitted. State separately whether WatchDog runtime discovery and Slack/Git relay have been accepted.
3. Stage **only** the approved registry/report changes (`git add` with explicit paths), inspect `git diff --cached --check` and the staged diff; `git diff --check` on an untracked file proves nothing. Use the project's permitted branch and integration policy. Do not presume all projects allow workers to push `main`.
4. Commit and make one ordinary **non-force** push to the authorized coordination ref. **The claim is published only after remote success/readback.** A draft, local commit, queue acknowledgement or successful notification is not a published role.
5. If another agent won a race or the push is rejected: preserve the local work; fetch again, reconcile actual claims and role order, update the draft if needed, and retry **as a new appropriately authorized Git publication**, never by force. If no safe resolution exists, report the exact conflict to the manager.
6. Keep the claimed position for the session's lifetime until an explicit authorized retirement or reassignment. Record the confirmed commit/ref in the final handoff or next checkpoint rather than inventing a self-referential commit SHA inside its own report.

## Required first report and ongoing checkpoints

Use the project's native naming convention. The starter default is `doc/Progress/progress_YYYY_MM_DD_cpxNNN_codex_<role>.md`; use an actually available checkpoint number and the repository's suffix case. The first report must include:

- Agent/role, date, native session identity **only where safe and verifiable**, workspace and canonical repository.
- Why that role was available; what was read; what work was authorized.
- Files actually changed, Git/test evidence, actual failures/refusals and unresolved uncertainty.
- Current state: local vs remotely published, native running vs idle, WatchDog detected vs not detected, mappings/permissions verified vs pending.
- Next useful task, blockers/permissions required, and a `## comment` space for authorized manager/lead continuation instructions.

At each bounded work checkpoint (starter default: up to two hours of continuous active work, unless the manager explicitly changes it), stop at a safe boundary, run relevant checks, publish an honest report and yield. A report does not automatically renew an active-time allowance.

## Work with other Codex sessions

- Read applicable `## comment` and authorized resume prompts **before** choosing work. Give the exact target agent, task scope, branch/commit and authorization; preserve older audit trails instead of deleting comments.
- Use Git Markdown progress reports as the **default durable coordination surface**. Prefer not to duplicate routine handoffs through Slack. If messaging is specifically required, verify the recipient's exact native session, provider authorization and current active reply parent before claiming delivery.
- Work in the assigned branch/worktree; avoid another agent's live scope. Under the starter policy the manager and designated integration lead resolve cross-agent conflicts and merge; individual workers do not self-authorize protected operations. Repository-specific durable owner overrides may change that.
- Preserve the at-most-once/no-replay distinction: claim before external effects where the runtime supports it; a timeout or unknown acknowledgement is **uncertain**, not permission to repeat. Later independent work may proceed without reviving stale effects.
- The native agent edits and commits; WatchDog only observes Git and relays. A Git commit is **not evidence** that WatchDog has observed it, a queue ACK is **not evidence** of native execution, and a Slack message is **not evidence** of model completion.

## Optional WatchDog operational activation (separate acceptance)

After the Git claim, check the installed product's current help/configuration and run read-only diagnostics if available (for example `codex-watchdog --version`, `codex-watchdog doctor`, `codex-watchdog workspace-discover`). Verify the actual host, workspace, native session/thread, current writer and provider mapping before opting into supervision. Ask the user to complete provider login, permissions or host trust decisions when necessary; do not invent credentials or silently enroll a different session.

If an exact session is not discovered, report **"Git collaborator claimed; WatchDog runtime binding pending"**. Do not mislabel source-only integration, simulated tests, a Hello, or a message sent to an inactive parent as successful two-way relay. Once operational, verify one newly authorized, harmless exact-session notification/reply end-to-end without replaying a prior request. Respect the runtime's configured ticket TTL, current grants and bounded retention; do not assume a particular provider is configured.

## Security and stopping conditions

- Never copy actual tokens, usernames, private repo URLs, hostnames, remote session UUIDs, raw transcripts, test data or personal details into this reusable skill or public examples.
- Do not export credentials, weaken filesystem/OS trust controls, install agents, register Slack bots, widen model tool permissions, provision paid compute, or initiate production deployments merely because the template mentions them.
- Stop the **affected action** on an ambiguous role, changed remote, broken upstream, unsafe native writer ownership, missing credentials/authorization, conflicting live work or failed Git push. Preserve unrelated healthy work and evidence.
- When a real approval is needed, ask the manager in the current final response with the exact blocker. Silence is not authorization. Report the smallest next step; never claim a new role or external effect without the actual proof.

**Completion checklist:** correct project/role rules read; first-free role confirmed; first checkpoint self-authored; relevant scoped tests/changes verified; non-force remote publication confirmed; next-task and manager `## comment` handoff ready; WatchDog monitoring/Slack registration explicitly marked **verified or pending**.
