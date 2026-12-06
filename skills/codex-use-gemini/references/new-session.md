# Gemini collaborator onboarding and native handoff

Use this reference for a new independent collaborator, a returning session, or
an explicitly authorized handoff into WatchDog. For a bounded inline review,
use [delegation.md](delegation.md) instead.

## Establish the project and host

Read the live root/nested `AGENTS.md`, canonical claims, latest relevant progress
and continuation instructions. Inspect worktrees, dirty/untracked work,
branch/upstream and the real repository root. For a new repository, use the
sibling [repository workflow](../../codex-with-watchdog/SKILL.md). Preserve
existing writers and roles; a worktree also needs coordination for overlapping
Git/file writes. Authorization from another project does not transfer.

Verify the actual official CLI, signature where supported, hash, installed
version/help and eligible model catalog. Select a concrete authorized model ID
and its real effort encoding; a catalog's High model variant is not proof of a
separate native effort field. Review existing instructions, tool permissions,
workspace access, sandbox, credits and startup integrations. Use existing
current-user authentication in place. No new account, copied credentials,
provider grant, global permission change or paid overage is supplied by this
skill. Reuse authorization already given for this task.

## One managed lifecycle

WatchDog **3.4.1** supports controlled CLI text sessions through the existing
HeadlessBackend/workspace catalog, native UUID enrollment, ownership/permission
checks, completed response, SessionRoutes/ticket and authorized human reply to
the **same original UUID**. OS-native IO adapters belong inside that lifecycle.
Do not add an output-only Agent, direct Slack sender, alternate queue or
hardcoded session/channel to work around a refusal. Retired `agy-output-*`
commands are not an onboarding path.

Check the installed `codex-watchdog --version`, relevant command `--help` and
current host acceptance. Public source, a frozen package, the installed main
monitor and a live per-workspace worker are separate evidence. Inspect the
current worker's executable/source revision and process birth, held native
custody and provider-listener ownership. Upgrading the main monitor need not
replace independently supervised older or source-based workers.

Windows and macOS have controlled native response and genuine human-reply
qualification. Linux source/package/core-monitor acceptance does not establish
Linux managed Gemini native IO. Use the current [platform guide](https://github.com/yesunhuang/codex-watchdog/blob/main/docs/PLATFORM_SUPPORT.md)
and the host's own receipts. Never infer all-platform parity or reboot, logoff
or pre-login survival from a detached process.

### New product-controlled text session

Use one trusted, explicitly opted-in canonical workspace and owner-private
control runtime. The existing bot must already have access to the approved
private channel and exact permitted human principals. Read the released
[canonical guide](https://github.com/yesunhuang/codex-watchdog/blob/v3.4.1/docs/antigravity-canonical.md)
and installed help before constructing arguments. This syntax outline uses
placeholders, not credentials or ready-to-run authorization:

```text
codex-watchdog agy-headless-config-status --snapshot-version 3
codex-watchdog --runtime <private-control> agy-workspace-enable-text --workspace <canonical-root> --channel <approved-private-channel> --executable <official-agy> --sha256 <reviewed-executable-sha256> --configuration-sha256 <reviewed-v3-configuration-sha256> --authorization-reference <existing-owner-instruction>
codex-watchdog --runtime <private-control> agy-workspace-launch --request-id <fresh-input-request-uuid> --model <verified-model-id> --effort <verified-effort> --prompt-file <owner-private-bounded-text-file>
codex-watchdog --runtime <private-control> agy-workspace-run
```

Use an argv array, no shell interpolation; keep sensitive context out of
command-line arguments. The request UUID identifies a deduplicated logical
input, **not** the native conversation. For a new product-owned launch omit
`--conversation`: the genuine native response supplies its UUID, and bounded
vendor-index checks verify its exact root. No manual native UUID is needed.
Multiple models/sessions receive separate exact bindings and generations.

This is a strict text policy denying model file/command/URL/MCP calls. Stable
project Hook/MCP files are recorded by bounded content hashes; file presence
alone does not fail consent. The vendor may start existing integrations outside
model tool calls, so review their actual startup authority separately. Unknown
startup effects or conflicting policy are blockers; do not delete/disable
project files to pass. Text bootstrap does not authorize the Gemini session to
edit a repository or claim its role through Git.

`agy-workspace-run` is foreground. Detach using the host's authorized normal
current-user supervision, with hidden helpers on Windows. Verify the running
worker and lifetime leases after launch; a stale owner record or service-start
receipt is insufficient. Preserve the existing sole listener and native FIFO.

### Existing UUID and a held TUI

A returning session retains its old role and full UUID. If its exact consent,
binding and policy remain valid, reuse them; do not reenroll on every restart.
An idle consented existing UUID can use the supported
`agy-workspace-launch --conversation <exact-existing-uuid>` path with its
reviewed model/effort. The native vendor-index root must match the qualified
root exactly; two worktrees are not interchangeable.

An ordinary separately launched `agy` TUI may hold the UUID's native FLOCK.
That prevents a competing WatchDog worker from executing it. Arbitrary TUI
startup is **not automatic transparent completed-answer capture**. Metadata
cursor/idle notices contain neither answer text nor an executable reply route.
Original VS Code observation remains outbound-only unless its own exact GUI
dispatch/sole-writer contract is actually proved. Headless completion is not
Codex Stop/attachment or an original-GUI response.

Before closing a non-owned TUI, require the current owner's express permission;
reuse an applicable permission already given. Preserve unfinished scientific
work, then recheck exact PID, process birth, OS user, full UUID/FLOCK, terminal,
current activity/root and the loaded executable's signature/inode/hash. Prefer
supported normal exit/EOF and prove process absence plus native lock release.
Any graceful OS signal needs specific authorization and fresh exact-process
proof. No forced kill, lock deletion, replacement UUID or terminal-parent kill.

If cwd/index roots differ, a loaded old binary path vanished, or the current
executable changed, report the exact platform-bound mismatch. Use only a
verified supported rebind or an expressly approved registered root. Never clone
a conversation, rewrite vendor databases, scrape transcripts/hooks for a shadow
relay or edit acceptance hashes. Identical-byte `agy-headless-relink-native`
relocation is not a version upgrade or permission to accept changed bytes.

Preserve an existing session's literal approved tools, sandbox, outside-root
policy and credit settings through a qualified compatible adapter. Do not
replace existing Git authority with a blanket no-tools policy or copy another
session's grants. Where supported, `agy-workspace-qualify-existing` requires a
paused control and an already-enrolled target with completed host qualification.
Its versioned migration takes a backup and stays paused until explicit
activation, with CAS rollback available. The migrated control is restricted to
that qualified UUID; it refuses a new-session launch or a different UUID. Follow the released
[data schema](https://github.com/yesunhuang/codex-watchdog/blob/v3.4.1/docs/antigravity-existing-native-schema.md);
do not fabricate qualification receipts. Initial existing-native acceptance is
zero-tool text; retained Git authority does not qualify a Git-tool result stream.
Manual `agy-headless-enroll`/`agy-headless-accept` is an advanced installed-help
path, not a shortcut around canonical authority or fresh-session discovery.

## Git role and coding authority are separate

For a genuinely new project collaborator with separately approved native Git
tools, direct **that session itself** to read live project rules, determine the
first actually free role and author its own first checkpoint/registry update.
Templates marked AVAILABLE are not live claims; offline roles remain held until
authorized retirement. Returning sessions resume their old role.

That session stages explicit authorized paths, checks the staged diff and
whitespace, validates, commits and non-force pushes to the approved branch.
Codex must not ghostwrite/publish for it and call that an independent claim.
On a claim race, preserve the draft, fetch and reconcile the actual canonical
role without force/reset. Codex reads back the remote commit/tree/paths/report
and native tool/result evidence. Local commit or self-reported push is not
remote publication. Do not widen tool permission simply to pass this step.

If a turn times out after possible Git effects, inspect saved captures and
remote state read-only. Report verified Git effects while keeping the native
turn uncertain. Never resend the role prompt or infer completion from a commit.

## Verify the answer and human reply

Before inviting a reply, require a genuine completed current native answer in
the correct private bot/thread with a real message ID/permalink and truthful
Machine, Workspace, Git repo, Root, Session and Model. A unique Hello,
notification, native stdout ACK or queue receipt alone is not that evidence.
Do not present a reply invitation without current exact mapping and authority.

Only the permitted **human owner** supplies the reply-phase test under that
active ticket. Show the real bot answer first. Do not use an application to
impersonate the human or repeat an already accepted human test merely to refresh
a report. Verify human admission, canonical FIFO input ID, original UUID and
generation, authorized current worker, executed model, completed native response
and genuine mapped bot return separately. Admission ACK is not completion.

Preserve claim-before-effect, native FIFO and at-most-once sends. Failed,
uncertain, timed-out and crash-left claims stay terminal for automatic replay;
later independent work may proceed when current authority permits. Never change
the payload under an old request ID. Track only the last N=4 still-valid tickets
per provider/session, with absolute 72-hour expiry. Consumed/closed/evicted
parents stay retired; do not reopen them for feedback.

Report independently: Git role publication; actual worker/version; native text
or coding qualification; provider delivery; human admission; same-UUID completed
reply. Claim bidirectional relay only when those relay gates pass. A canonical
session awaiting the human test is PENDING HUMAN REPLY; a queued input is
ADMISSION ONLY. For other limited paths use OBSERVE ONLY, OUTPUT ONLY or
UNSUPPORTED with the exact missing gate. OUTPUT ONLY never names an approved
alternative engine. A normal
upgrade preserves compatible profiles, unknown fields, secure stores, grants,
routes, queues and terminal claims with a usable rollback; it is not fresh setup.

## Onboarding checklist

- Read the live project/owner scope; preserve current work and returning roles.
- Verify installed product/current worker, native CLI/model and effective policy.
- Prove exact root/UUID/generation and current sole native custody, or complete
  the expressly authorized graceful handoff and compatible qualification.
- Use one canonical opt-in workspace launch; for a new target let native
  discovery supply the UUID. Keep coding/Git authority separate from text scope.
- Verify genuine native answer and exact private bot ticket; then accept only
  the real permitted human reply and verify its same-UUID completed return.
- Record actual host, images/source, model, process/custody, FIFO/route/message
  evidence and pending gates privately. Keep portable examples free of live
  usernames, machines, UUIDs, channel IDs, roots, credentials and transcripts.

## Troubleshooting

| Observation | Decision |
| --- | --- |
| Raw TUI holds the native UUID lock | Preserve it; arrange an expressly authorized graceful handoff. Do not create a second writer. |
| Indexed root, cwd or signed image differs | Stop that attach; qualify a supported rebind/registered root and current executable. No database rewrite. |
| Existing tools differ from strict-text consent | Preserve their literal policy; qualify a compatible adapter. No silent grant removal or widening. |
| Hook/MCP file exists | Review bounded content and startup authority; presence alone is not failure. Unknown startup effects remain a blocker. |
| New release installed, old workspace worker still live | Report both versions; coordinate that worker separately. Do not stop it or claim it upgraded by inference. |
| Only metadata, stdout ACK or queued admission exists | Report the observed layer; do not claim a completed bot reply or human roundtrip. |
| Result exists but current route/worker authority was lost | Retain evidence and terminal claim; no completion send or replay. |
| Protected Windows task rejects the approved action change | Explain the actual ACL boundary; prepare the exact Administrator step. Never weaken task ACLs or repeat a successful step. |
| macOS asks consent for a newly signed/ad hoc binary | Explain the exact requested folder/code-identity boundary and obtain real OS consent if needed. Do not reset privacy or request unrelated broad access. |
| Repo credential helper fails although Slack/text works | Report Git as a separate missing gate. Use the repository's authorized credential-owner workflow; no copied keys or replacement grants. |
| Closed ticket has no duplicate feedback | Expected retirement; use a later valid independent ticket, never reopen the old parent. |

When a real decision or consent is needed, end the affected action with the
exact question/blocker in the final handoff. Continue unrelated authorized work.
