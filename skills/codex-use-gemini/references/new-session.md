# New independent CLI collaborator

Use this path only when the task calls for a new independent collaborator. A
bounded delegation can instead return text to Codex without joining a project.

## Prepare a project, not an inherited session

For a new repository, use the sibling
[repository workflow](../../codex-with-watchdog/SKILL.md) to establish an
authorized canonical remote/coordination branch and a reviewed `AGENTS.md`.
Scaffolding is not a role claim. For an existing repository, read its live rules,
latest published reports/claims and authorized continuation prompts; do not
replace its contract or import another project's permissions.

Inspect worktrees, dirty/untracked work, branch/upstream and real repository root.
Prepare a separate suitable worktree or independent clone when needed. The user
must authorize the actual canonical destination, files and Git operations;
approval from an unrelated WatchDog project does not transfer. Preserve existing
native CLI/GUI writers and unrelated roles. A shared worktree also needs explicit
coordination for overlapping file/Git writes, beyond per-session native custody.

## Start and prove a genuinely new native session

Check the installed CLI's official help before constructing arguments. In the
documented Antigravity CLI, start from the intended repo with an explicit model;
omit `--continue`, implicit/latest selection and every old conversation ID. If
the installed version needs a documented explicit-new selector, use that exact
verified syntax; never invent `--new-session` or similar flags. Confirm afterward
that the returned full UUID is new and distinct from existing mappings.

For a supported streaming CLI, the documented form is an argv array equivalent
to `agy --model <verified-model-id> --input-format stream-json --output-format
stream-json --print-timeout <bounded-duration>` with one user JSON object per
stdin line. Keep prompts out of shell strings/process arguments. Interactive
startup is a different mode: inspect its current help, preserve its terminal
ownership and arrange a normal user-controlled exit/handoff.

See the official [headless protocol](https://antigravity.google/docs/cli/headless/)
and [conversation selection](https://antigravity.google/docs/cli/conversations/).
One stream can contain multiple turns; qualify each current turn and preserve
exact session correlation. Do not mistake a process/tunnel health receipt for a
model response or a new process for a new conversation.

Read back native `init` identity and the current OS owner/host, executable/model,
actual cwd and canonical repo. Prove current sole native writer ownership using
the supported runtime's exact resource/process-birth mechanism. A title, latest
cache, UUID substring in argv or an idle model status is insufficient. Do not
stop another writer, delete locks or create a replacement session to pass this
gate. Keep distinct full UUID/generation/owner mappings for multiple sessions.

## The new Gemini session claims its own project role

Provide a bounded instruction directing **that session itself** to:

1. Read the live root/nested `AGENTS.md`, current canonical claims and latest
   applicable progress/manager comments. Fetch and fast-forward only when
   authorized and safe; preserve dirty/divergent work and stop that operation
   on ambiguity.
2. Determine the first actually free position under this project's authority.
   An all-`AVAILABLE` example table is a template, not live role state. Published
   claims and offline actors retain their roles until authorized retirement.
   Another repository has a separate namespace. A returning session resumes
   its old role instead of claiming twice.
3. Author its **own** first checkpoint and any permitted registry row, using the
   project's existing naming/format. State its real native identity, authorized
   scope, what it actually read/did and which operational layers remain pending.
   Codex must not ghostwrite a report or push on its behalf and call that an
   independent Gemini claim.
4. Stage explicit approved paths, inspect the staged diff and staged whitespace
   check, run relevant validation, and make its own commit/non-force push to
   the authorized coordination branch. An empty diff check before adding an
   untracked report is not validation of that report.
5. On a claim race or rejected push, preserve the local draft, fetch canonical
   state and reconcile the actual first-free role before a new authorized Git
   publication. Never force-push, reset away work or overwrite the winner.

Codex independently reads back the remote commit, parent/tree, changed paths,
report contents and native tool/result evidence. A local commit or claimed push
is not remote publication. Preserve a minimal private receipt and report the
actual confirmed ref after publication rather than inventing a self-referential
SHA inside the first checkpoint.

If a native turn times out after possible Git effects, inspect saved captures
and canonical Git state read-only. An independently verified commit/push can be
reported as such while the native turn stays uncertain. Do not resend the role
prompt or infer model completion from the Git result. Preserve partial work and
continue only later independent, properly authorized actions.

## Operational enrollment is a separate gate

Inspect the **installed** WatchDog version/help and accepted backend capabilities.
Use current supported opt-in registration, reviewed native coding policy and
sole-writer handoff. Repository read/write/Git approval is different from the
initial text-only delegation policy. Never broaden a tool grant merely to make
onboarding pass; report its exact limitation.

Manual exact-UUID enrollment is an advanced fallback on versions that expose it.
For versions whose help actually supports these commands, the order is:

```text
codex-watchdog --runtime <private-runtime> agy-headless-enroll <reviewed-options-from-installed-help>
codex-watchdog --runtime <private-runtime> agy-headless-accept --acceptance <fresh-private-native-evidence>
```

These are syntax outlines, not directly runnable templates. Supply the exact
approved cwd/repo, executable/configuration/model/policy pins, full native UUID,
new generation and current owner. An existing exact binding should survive a
normal restart without re-registration or a new role claim. Preserve uncertain
claims and old queues; never reset state or copy another session's acceptance.

Workspace-level opt-in **automatic discovery is a future/conditional product
path, not an accepted deployed capability supplied by this skill**. Check the
actual installed version and its native acceptance before using such a path.
Do not claim it shipped because source, a draft PR or a disposable test exists.
If it becomes supported, require explicit trusted-workspace authority, bounded
read-only vendor metadata, separate exact generations, safe writer handoff,
at-most-once enrollment/Hello and opt-out. No latest-session fallback, transcript
scan, vendor database write or transferred bot grants is justified.

Reuse compatible current-user provider authentication in place. Verify the exact
authorized Slack/Git destination/principals for this new target; create only the
fresh session-specific route/Hello allowed by the project. Never copy old reply
parents, bot ACLs, tokens or permissions. A successful Slack post proves only
provider delivery. Under that new current parent, verify one newly authorized
benign input, durable admission to this UUID, one native model completion and
the mapped result. A queue ACK does not prove the latter steps. Preserve native
FIFO, at-most-once claims and the installed ticket TTL/retention policy.

Until all layers pass, use precise status such as **“Git collaborator published;
WatchDog operational acceptance pending: <specific gate>.”** A native CLI result
does not establish original-editor GUI attachment or GUI Stop semantics.
