# Delegate: Codex-owned task and optional inline helpers

Delegate work returns only to its upstream Codex, which retains the independent
monitored identity. Never create a Gemini WatchDog role, monitor, Git observer,
Slack route/ticket or worker enrollment. Authorized implementation may use
task-scoped native tools; the helpers below cover only inline no-tools work.

The helpers use Python 3.9+ standard library. `scripts/contract.py` is offline:
it validates/plans requests and parses an explicitly supplied saved capture.
It launches no process or model. `scripts/live_runner.py` makes one authorized
native Antigravity CLI attempt and creates private claims/captures/receipts.
Neither helper installs software, authenticates accounts, edits a project,
claims a role or enrolls WatchDog. Other official Gemini CLI variants require
their own verified syntax/policy; do not feed them Antigravity arguments.

## Request and invocation

Request schema1 contains `request_id` (fresh UUID), `backend="agy"`, explicit
`model`, absolute `cwd`, `prompt`, optional `context` list of `{label,text}`,
`tools="none"`, `timeout_seconds` (1–300), `max_output_bytes` (256–1048576), and
optional exact `continuation_id`. Context is inline and approved by the caller;
the helper never collects repository files. Keep the combined input below64KiB.

```text
python scripts/contract.py plan <request.json>
python scripts/contract.py parse <request.json> <saved-capture.json>
python scripts/live_runner.py <request.json> --executable <official-absolute-executable> --sha256 <reviewed-hash> --state-dir <private-state> --authorization <authorization.json>
```

The planner's `execution_ready=false` is intentional. It does not establish
effective permissions, account entitlement, sandboxing or live model execution.
Continuation names one verified delegation session, never implicit latest or an
editor session. Continuing cannot make an uncertain earlier effect replayable.

The live runner requires an empty approved cwd outside every Git repository,
private state outside cwd, reviewed executable/version and current configuration
snapshot. This is the **inline text-only path**; it deliberately refuses a real
developer repo. For delegated repository work use a verified native tool path
within the Codex-owned scope, without WatchDog enrollment. Use Join only for an
actually independent peer. This helper's session-only strict denials cover file/tool,
network, shell and MCP families; paid-credit use and slash expansion are off.
Review actual installed-version semantics and inherited customizations first.
The policy is not an OS containment guarantee for arbitrary vendor code.

Authorization schema1 records `request_id`, canonical `request_sha256`, nonempty
`instruction_reference`, `scope="bounded-text"`, `model`, `cli_version`,
`configuration_reviewed=true`, `account_route_reviewed=true`,
`private_state_reviewed=true`, explicit `kill_owned_child_authorized` (default
choice: `false`, unless governing scope permits terminating this owned child),
`configuration_snapshot_sha256`, and the absolute current private model-catalog
file plus its `model_catalog_sha256`. These fields record actual prior review;
creating a JSON receipt does not grant permission or prove entitlement. Obtain
the catalog/version through the verified official CLI, check the selected model
is eligible, and keep the raw evidence private. Use
`live_runner.configuration_snapshot()` to pin the reviewed documented
customization surface; a hash alone is not that review.

No CLI, catalog, entitlement, credentials or permission is bundled here. If
local help lacks any used flag/settings semantic, stop before dispatch and report
that exact unsupported boundary. Consult official
[headless](https://antigravity.google/docs/cli/headless/) and
[permissions](https://antigravity.google/docs/permissions/) documentation rather
than trying an unsafe fallback. The current host's successful test says nothing
about another host or a newer binary.

## Claims, transport and saved parsing

Before Popen, the runner writes `<request-id>.claim.json` exclusively and fsyncs
the request/model/executable/cwd/policy/authorization identity. Any old or partial
claim refuses launch, even when the caller changes the payload. It drains stdin,
stdout and stderr concurrently, with bounded storage,1024 events/64KiB lines
and a deadline. It never searches for or terminates other processes. The default
graceful-only mode preserves uncertainty if its child remains live; do not claim
that child exited or retry its input. An explicitly authorized optional mode may
terminate only the owned child at the hard transport deadline. Long-lived native
handoff requires the supported runtime's custody fences, not this one-shot text
runner. An owned child's exit does not prove provider-created background work
stopped. POSIX state checks owner/mode; Windows ACL privacy is an explicit caller
review recorded in the authorization, not a guarantee made by this portable helper.

Capture schema1 has `stdout`, `stderr`, integer `exit_code` and boolean
`timed_out`. Strict UTF-8/JSON and duplicate-key rejection apply. Acceptance
requires one init/terminal result, exact UUID/cwd, current user/response turn,
actual matching model and strict permission mode, no tool/subagent/error events,
no diagnostic/stderr and confirmed transport closure. A print-timeout diagnostic
overrides exit zero and `SUCCESS`. Unknown/missing model or turn evidence remains
unverified. Vendor-reported identity is evidence, not cryptographic attestation.

Raw private captures permit separate derived parsing after a parser correction.
Never overwrite the original receipt, remove a claim or invoke the model again
to hide a timeout/unknown result. Receipts contain hashes, sizes, timing, model,
session, turn and usage evidence; raw answers remain private. Review returned
code and its relevant tests separately. Time/output caps are not billing caps.

## Verification scope

Bundled tests use synthetic captures and ordinary local fixture subprocesses,
with no provider/model/account calls. They exercise parser rejection, durable
claims, argv/stdin isolation, concurrent I/O and bounded failures. Run:

```text
python -m unittest discover -s tests -v
```

Native smoke evidence belongs in the calling project's private checkpoint,
including actual host/version/model and remaining limits; never paste it into
these portable examples or claim global cross-platform native acceptance.
