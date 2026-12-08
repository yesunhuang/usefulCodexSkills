# Useful Codex Skills

A small, curated collection of reusable agent skills for coding, research workflows, multi-agent collaboration, and writing. Some were developed for our own workflows; others are redistributed or adapted from external projects, with upstream attribution below.

Each skill lives in `skills/<name>/`, with its entry point in `SKILL.md`. Skills are independent: install only the ones you need, and review any accompanying scripts before running them.

## Skill catalog

| Skill | What it does | Origin |
| --- | --- | --- |
| [`codex-with-watchdog`](skills/codex-with-watchdog/SKILL.md) | Bootstraps a repository for WatchDog-style multi-agent collaboration, or joins an existing project: read `AGENTS.md`, claim the first available role, publish a checkpoint, and distinguish Git onboarding from runtime session registration. Includes a non-destructive bootstrap helper and starter templates. | In-house (WatchDog workflow) |
| [`codex-use-claude`](skills/codex-use-claude/SKILL.md) | Delegates bounded implementation and repetitive coding tasks to Claude CLI while Codex retains task scoping, review, tests, security decisions, and integration responsibility. | In-house |
| [`codex-use-gemini`](skills/codex-use-gemini/SKILL.md) | Separates Codex-owned Delegate tasks (no WatchDog enrollment) from independent Join peers with native project tools and one canonical Git-wake/Slack lifecycle. Covers native custody, held-TUI handoff, staged acceptance and optional inline no-tools helpers. | In-house |
| [`overleaf-git-sync`](skills/overleaf-git-sync/SKILL.md) | Synchronizes a LaTeX manuscript **subdirectory** in a Git monorepo with an Overleaf Git project. Includes a PowerShell bridge and optional GitHub Actions workflow, with pull-first conflict handling and no force-push. | In-house workflow |
| [`anti-defensive-writing`](skills/anti-defensive-writing/SKILL.md) | Revises prose to remove unnecessary disclaimers, hedging, and defensive framing without erasing genuine methodological or factual limitations. | Third-party, excerpted/adapted |
| [`humanizer`](skills/humanizer/SKILL.md) | Spots formulaic AI-writing patterns and rewrites prose more naturally while preserving meaning and facts. The bundled copy includes the upstream plugin/validation files. | Third-party, bundled upstream snapshot |
| [`ponytail`](skills/ponytail/SKILL.md) | Guides coding agents toward the smallest complete change using existing code, the standard library, and platform features. | Third-party, standalone upstream skill |

## Installation and use

Clone this repository with an account that has access, then copy the desired **skill directory** into your agent's skill-search path. For example, for a user-level Codex skill on macOS/Linux:

```bash
mkdir -p ~/.agents/skills
cp -R skills/codex-with-watchdog ~/.agents/skills/
```

For a project-level Codex setup, use `<project-root>/.agents/skills/` instead. Other agents may use different skill directories; consult that agent's documentation. Invoke a discovered skill by its name (for example, `$codex-with-watchdog`) or ask the agent to use it.

Read each `SKILL.md` for prerequisites and operational limits. A skill file does **not** install provider CLIs, authenticate accounts, grant access to private repositories, register WatchDog sessions, or authorize external actions by itself.

## Credits and upstream licenses

We are grateful to the authors of the third-party skills included here:

- **[Humanizer](https://github.com/blader/humanizer)** — by **Siqi Chen (`@blader`)**, distributed under the **MIT License**. The copy in `skills/humanizer/` is a bundled snapshot (declared version 3.0.0), not a live mirror; its original copyright and license notice are preserved in [`skills/humanizer/LICENSE`](skills/humanizer/LICENSE). Humanizer also credits Wikipedia's [“Signs of AI writing”](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing) as a source for its pattern taxonomy.
- **[Anti-Defensive Writing](https://github.com/Kiterlin/anti-defensive-writing)** — credited to **Kiterlin and contributors**, under the **MIT License**. The version in `skills/anti-defensive-writing/` is a shortened excerpt/adaptation of the upstream skill; its copyright and permission notice are preserved in [`skills/anti-defensive-writing/LICENSE`](skills/anti-defensive-writing/LICENSE).
- **[Ponytail](https://github.com/DietrichGebert/ponytail)** by **Dietrich Gebert**, under the **MIT License**. Includes the [standalone skill](https://github.com/DietrichGebert/ponytail/blob/ebd8654c2c627f721eb8f9c0d1bd4090a29f9e10/skills/ponytail/SKILL.md) and its [license notice](skills/ponytail/LICENSE). The upstream plugin provides lifecycle hooks and companion skills.

The other skills in this catalog were assembled for our workflows; the WatchDog-related skill is based on our own [Codex WatchDog](https://github.com/yesunhuang/codex-watchdog) development practices. Mention of Overleaf, GitHub, Claude, Codex, or WatchDog does not imply sponsorship or endorsement by their vendors or the authors of third-party projects.

**Licensing is per skill.** This repository does not assign a blanket license to every directory. When redistributing or modifying an upstream-derived skill, retain its attribution and the license notices required by its own terms.

## Maintaining the collection

- Keep each skill self-contained under `skills/<name>/`, with a clear `SKILL.md` and any required supporting assets.
- Prefer portable placeholders over machine-specific paths. Never commit credentials, access tokens, private session IDs, sensitive runtime records, or real conversation transcripts.
- When importing or updating a third-party skill, record the original author, upstream repository, relevant license, and material local modifications. Keep required license files.
- Describe a capability as supported only when its documented prerequisites and acceptance checks are actually satisfied; distinguish templates and planned functionality from running integrations.
- Update the catalog whenever a new skill is **merged**, renamed, or removed.
