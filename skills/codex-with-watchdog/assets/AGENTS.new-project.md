# <PROJECT_NAME> — multi-agent collaboration contract

> Customize this file before publishing it. This is a **new-project template**, not a list of roles available in any existing repository. WatchDog observes and relays; agents own Git and their own decisions.

## Project setup (fill in)

- Canonical Git remote: `<CANONICAL_REMOTE>` (omit embedded credentials).
- Coordination branch: `main` (change if the project uses another branch).
- Manager / owner: `<AUTHORIZED_MANAGER_ROLE>`.
- Progress reports: `doc/Progress/`.
- Default continuous work checkpoint: **2 hours**, configurable by explicit manager instruction.
- Default integration authority: Manager and successfully claimed Codex A.
- Worker branches: `codex-<role>/<task>`; workers do **not** gain integration/force-push rights from this template.
- WatchDog native-session discovery, provider bindings and runtime deployment are **separate opt-in operations**, not automatically enabled by this file.

## Mandatory first-free identity claim

Every new independent Codex project session must claim the alphabetically first genuinely free role before substantial work. A returning session keeps its prior role. Offline/idle sessions retain roles until explicitly retired by the manager.

1. Read this file, any applicable current manager `## comment`, and fresh published progress reports.
2. Verify a clean or safely preservable working tree; fetch the canonical remote and update via fast-forward only when authorized.
3. Reconcile the registry with actual published claims. A stale `AVAILABLE` row does not override an already published claim; resolve ambiguity before acting.
4. Update only the first truly available row and author the first dated checkpoint in `doc/Progress/`.
5. Stage explicit files; inspect the staged diff and `git diff --cached --check`; commit and non-force push to an authorized ref.
6. **Only a confirmed remote publication establishes the claim.** If the push races another claim, fetch/reconcile and select the correct next slot; never force-push, discard a competing claim or impersonate a different agent.
7. If every listed role is claimed, append the next alphabetically named role using the same process.

### Agent registry — initial template state only

| Agent | Status | Claimed at (UTC) | Branch or worktree | Notes |
| --- | --- | --- | --- | --- |
| Codex A | AVAILABLE | — | — | Default integration lead after claim |
| Codex B | AVAILABLE | — | — | Worker |
| Codex C | AVAILABLE | — | — | Worker |
| Codex D | AVAILABLE | — | — | Worker |
| Codex E | AVAILABLE | — | — | Worker |

## Scope, branches and integration

- Codex A and the Manager handle cross-agent conflict resolution, integration and merges by default. The Manager can grant narrower exceptions through a durable, explicit `## comment` identifying agent, operation, branch/commit and checkpoint.
- Workers may change assigned files, run tests, commit/push their own branches and publish checkpoint reports. Do not edit another agent's worktree, merge someone else's PR, rebase shared history, force-push or decide disputed behavior without authority.
- Direct changes to the coordination branch require explicit project-specific permission; **another repository's standing Git approval does not transfer here**.
- Prefer small independent scopes and regular coordination checkpoints. Preserve unrelated untracked changes and active workers.

## Required checkpoints and reports

Use `doc/Progress/progress_YYYY_MM_DD_cpxNNN_codex_<role>.md` (adapt letter case and checkpoint numbering to this project). Every checkpoint states: scope, actual changes, tests and evidence, failures/uncertainty, current native/Git state, next step and blockers. End with a `## comment` section for the Manager/integration lead.

Before the continuous-work limit, stop starting large new tasks, reach a safe state, run feasible tests, write/publish an honest report and yield to the Manager. Writing a report **does not** renew the same uninterrupted time allowance.

Read and preserve the latest applicable authorized `## comment` before resuming. Never erase someone else's instructions or claim that Git publication proves another agent actually read the handoff. Manager approvals are scoped, nontransitive and must not be inferred from silence.

## WatchDog and communication boundaries

- The WatchDog program may **observe** Git, detect native session lifecycle and relay authenticated messages; **only Codex agents write Git**.
- Git Markdown reports/`## comment` are the default coordination method. Avoid routine duplicate Slack announcements. Other message transports are optional and require their own verified configuration and grants.
- Verify exact repository, host, workspace, native session and current writer before any relay or wake. Never assume that installing a skill, opening a CLI, committing a report or sending a notification proves the runtime is attached.
- Preserve live-work exclusivity, durable claim-before-effect, FIFO, one-shot/expiring reply tickets and bounded state. Never replay a completed or uncertain external effect to get a cleaner response. A stale ticket, ambiguous owner or missing ACL must fail closed **for that action** while unrelated work continues.

## Data, permissions and stop conditions

- Never put credentials, tokens, private account URLs, raw logs or sensitive files in reports, examples or public artifacts.
- Preserve active native sessions, user data, security settings, repositories, branches and assigned roles. Prefer backups and reversible changes for stateful operations.
- Ask the Manager for any unavailable authority (new account login, provider grant, integration rights, privileged host action, major dependency or release deployment). An absent answer is not approval.
- Distinguish **local draft**, **committed**, **remote-published**, **WatchDog-discovered**, **reply-enabled**, and **native-executed** statuses in every report. No fabricated success or hidden failure.
