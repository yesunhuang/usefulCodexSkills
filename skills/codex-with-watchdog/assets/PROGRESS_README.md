# Agent progress and durable handoffs

Agents write dated, self-authored checkpoints here using the rules in root `AGENTS.md`.

The starter report format is in the installed `codex-with-watchdog` skill at
`assets/FIRST_CHECKPOINT.template.md`. A claim is effective only after successful
publication to the designated canonical Git ref. Published reports and live
role claims take precedence over any unmodified example registry.

Use `## comment` for new manager/integration-lead instructions. Do not silently
rewrite or delete other agents' comments. Distinguish Git handoff publication,
WatchDog runtime observation and actual native-session pickup.

Do not commit tokens, credentials, private transcripts or raw provider logs.
