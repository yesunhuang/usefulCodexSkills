---
name: overleaf-git-sync
description: Sync a self-contained LaTeX manuscript subdirectory in a Git monorepo bidirectionally with an Overleaf Git project, locally or through a safe GitHub Actions bridge, while keeping the normal branch clean and preserving subtree mapping.
---

# Overleaf ↔ Git monorepo sync skill

## Purpose

Use this workflow when a normal Git/GitHub repository contains a **self-contained LaTeX manuscript subdirectory**, but only that manuscript should be mirrored to an Overleaf project.

The desired architecture is:

```text
GitHub / normal repository
├── notes/
├── experiments/
├── scripts/
└── path/to/manuscript/        ← ordinary directory in the main repo
        │
        │ subtree projection
        ▼
Overleaf Git repository
├── main.tex
├── references.bib
├── figures/
└── ...
        ↓
Overleaf cloud compilation
```

This is **not a Git submodule** and does **not** create a separate manuscript repository on GitHub. Overleaf is a second Git repository whose root corresponds to the contents of one directory in the monorepo.

The normal repository remains the source of truth for the full research project. Overleaf only sees the selected manuscript directory.

## Two supported sync modes

This bundle supports two complementary modes.

### Local PowerShell bridge

`sync_overleaf.ps1` runs from the user's normal clone and provides explicit bidirectional synchronization.

```text
main manuscript subtree
        ↕
sync_overleaf.ps1
        ↕
Overleaf project root
```

It records the last imported Overleaf commit in a **local-only Git ref** under `refs/overleaf-sync/`.

### Optional GitHub Actions bridge

`sync-overleaf-action.yml.example` provides a cloud bridge for repositories hosted on GitHub.

```text
GitHub main manuscript push
        ↓ automatic
GitHub Action
        ↓
Overleaf

Overleaf web edit
        ↓ manual workflow dispatch
GitHub Action
        ↓ 3-way import
GitHub main
```

The cloud bridge stores its persistent synchronization marker on an internal GitHub branch, normally:

```text
overleaf-sync-state
```

The user should **always work on `main`**, or the configured normal branch. `overleaf-sync-state` is internal bookkeeping only and should not be edited manually.

The cloud bridge intentionally does **not** poll Overleaf on a timer. Overleaf does not provide a project-edit webhook through the Git bridge, so automatic reverse synchronization would otherwise require wasteful polling or an external webhook service. GitHub → Overleaf is event-driven and automatic. Overleaf → GitHub is triggered with **Run workflow**.

## Why this implementation

Avoid using `git subtree split --rejoin` for routine synchronization. `--rejoin` can attach synthetic subtree history back to the normal branch and make the repository appear dozens of commits ahead even when the final file tree is unchanged.

Avoid force-pushing Overleaf. Current Overleaf Git bridges may reject forced pushes, and force updates can destroy collaborator or web-editor changes.

Avoid using Overleaf's direct GitHub synchronization for an existing monorepo subtree mapping. That integration is conceptually repository-root ↔ project-root and does not preserve an arbitrary `path/to/manuscript` projection inside a larger repository. This skill keeps the monorepo layout intact.

The local and cloud bridges instead use the same core ideas:

- keep the user's normal worktree on the normal branch;
- represent the manuscript as a projection from one Git subtree to the Overleaf repository root;
- import Overleaf changes using a binary-safe 3-way Git patch;
- use a disposable detached worktree based on the current Overleaf head for pushes;
- never force-push;
- refuse to guess when histories or edits genuinely conflict.

## Prerequisites

- Git installed.
- Windows PowerShell or PowerShell 7 for the local helper scripts.
- An Overleaf plan/account with Git integration.
- The manuscript must be self-contained under one repository directory. LaTeX class/style files, bibliography, and committed figure assets required by Overleaf should live inside that directory or otherwise be available on Overleaf.
- Local LaTeX is **not required**. Overleaf can remain the only LaTeX compiler.
- For GitHub Actions mode, the repository must allow GitHub Actions and the workflow must have `contents: write` permission.

## Files in this bundle

- `sync_overleaf.ps1` — local bidirectional sync helper.
- `setup_overleaf_action.ps1` — one-time helper that seeds or refreshes the GitHub Actions sync-state branch after both sides are known to match.
- `sync-overleaf-action.yml.example` — safe pull-first GitHub Actions workflow template.
- `overleaf-sync.example.json` — per-project configuration template shared by the PowerShell helpers.
- `SKILL.md` — this guide.

## Install the skill on another computer

Extract the ZIP and copy the `overleaf-git-sync` folder into your user's `.agents/skills/` directory. The resulting path is `~/.agents/skills/overleaf-git-sync/SKILL.md` (`%USERPROFILE%\.agents\skills\overleaf-git-sync\SKILL.md` on Windows). Open Codex and invoke `$overleaf-git-sync`. If it does not appear, restart Codex. [Codex skill locations](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills).

# Local setup

## 1. Create or choose an Overleaf project

To send a GitHub manuscript to a new Overleaf project, open the Overleaf project dashboard, choose **New Project → Blank Project**, enter a name, and click **Create**. Start with a blank project because the `init` command will replace its starter files with your manuscript. To import an existing Overleaf project into GitHub, open that project and follow the first-time import section below. [Create an Overleaf project](https://docs.overleaf.com/getting-started/your-first-project).

In the Overleaf editor, open **Integrations → Git** and copy the Git URL. In the classic editor, use **Menu → Git**. When prompted by Git, use `git` as the username and an Overleaf Git authentication token as the password. Generate a token from that Git dialog or your Overleaf Account Settings. Store the token in your credential manager. [Overleaf Git authentication](https://docs.overleaf.com/integrations-and-add-ons/git-integration-and-github-synchronization/git-integration/git-integration-authentication-tokens).

An Overleaf Cloud Git URL usually has this form:

```text
https://git@git.overleaf.com/<PROJECT_ID>
```

Do not share the Git authentication token in chat, source files, or Git history.

## 2. Add Overleaf as a second remote

Open a local clone of the GitHub repository. Confirm that `origin` points to GitHub and that your checkout is on the branch you will configure as `mainBranch`.

```powershell
git remote -v
git branch --show-current
git remote add overleaf 'https://git@git.overleaf.com/<PROJECT_ID>'
git ls-remote --heads overleaf
```

Substitute the Git URL copied from Overleaf. If the `overleaf` remote already exists, verify its URL with `git remote get-url overleaf`. The branch reported by `git ls-remote` is the value for `remoteBranch`. For example, `refs/heads/master` means `master`. A fresh GitHub clone needs the Overleaf remote added locally.

## 3. Install the local helper

Copy these files to the repository root:

```text
sync_overleaf.ps1
overleaf-sync.example.json
```

Copy the example config:

```powershell
Copy-Item .\overleaf-sync.example.json .\overleaf-sync.json
```

Edit `overleaf-sync.json`.

Example:

```json
{
  "mainBranch": "main",
  "prefix": "path/to/self_contained_manuscript",
  "remote": "overleaf",
  "remoteBranch": "main",
  "actionStateBranch": "overleaf-sync-state",
  "actionStateFile": ".overleaf-sync-state"
}
```

`prefix` is the repository-relative path whose **contents** should appear at the root of the Overleaf project.

The final two fields are used by the optional GitHub Actions setup. The local sync helper ignores them.

Commit the helper/config if desired:

```powershell
git add sync_overleaf.ps1 overleaf-sync.json
git commit -m "Add Overleaf sync helper"
```

The local script requires a clean worktree before it runs.

## 4. First-time GitHub → Overleaf export

For the new blank project from step 1, confirm that the configured manuscript directory is committed on `mainBranch`, the working tree is clean, and the `overleaf` remote points to that new project. Then run:

```powershell
.\sync_overleaf.ps1 init
```

This creates a **normal fast-forward commit on top of Overleaf's existing project history** that replaces the project contents with the selected local manuscript tree.

It does not use `git push --force`.

In Overleaf, select the manuscript's entry file under **Settings → Compiler → Main document**, then click **Recompile**. [Set the Overleaf main document](https://docs.overleaf.com/getting-started/recompiling-your-project/the-main-document).

## 5. First-time Overleaf → GitHub import

To import into an existing GitHub repository, use your normal local clone. For a new GitHub repository, create it with a README to establish the default branch, then clone it. Run these steps from the repository root on the configured `mainBranch` with a clean working tree. Configure the Overleaf remote and `overleaf-sync.json` as in steps 2 and 3.

### Import into a new manuscript directory

Use a repository-relative `prefix` such as `papers/my-paper`. Fetch the current Overleaf project and confirm that the target directory is available.

```powershell
$settings = Get-Content -Raw .\overleaf-sync.json | ConvertFrom-Json
$prefix = ([string]$settings.prefix).TrimEnd('/', '\')
$remote = $settings.remote
$remoteBranch = $settings.remoteBranch
git fetch $remote $remoteBranch
git status --short
Test-Path -LiteralPath $prefix
```

Proceed when the fetch succeeds, the status is empty, and `Test-Path` returns `False`. Import the exact Overleaf file tree under the prefix and review what Git staged. [Git read-tree documentation](https://git-scm.com/docs/git-read-tree).

```powershell
git read-tree "--prefix=$prefix/" -u "refs/remotes/$remote/$remoteBranch"
git diff --cached --stat
```

After reviewing the staged files, commit them, establish the local sync baseline, and push the manuscript to GitHub.

```powershell
git commit -m "Import Overleaf manuscript"
.\sync_overleaf.ps1 pull
git push origin $settings.mainBranch
```

The initial GitHub commit contains the current Overleaf project files. Earlier project history remains available in Overleaf's Git repository. If GitHub requires a pull request, publish the import through that process and return to the updated `mainBranch` before running local sync.

### Connect a manuscript directory that already exists on GitHub

Run `.\sync_overleaf.ps1 pull` on the clean, configured branch. The helper looks for an Overleaf commit whose entire file tree matches the committed GitHub manuscript directory. When it finds a baseline, it imports newer Overleaf changes. Review the result and push it to GitHub.

If there is no matching baseline, clone Overleaf into a separate directory and compare its files with the GitHub manuscript directory. Reconcile the differences, commit the agreed manuscript on GitHub, and bring Overleaf to that same file tree. Fetch Overleaf again, then run `pull` to establish the baseline. Reserve `init` for the new blank project in step 4.

# Local routine use

## Bidirectional sync

Normally use only:

```powershell
.\sync_overleaf.ps1
```

This means:

```text
fetch Overleaf
→ import new Overleaf/web edits into the manuscript directory
→ create one normal local commit if needed
→ push the resulting manuscript tree back to Overleaf if local changes exist
```

The current branch remains the normal branch throughout.

## Pull only

```powershell
.\sync_overleaf.ps1 pull
```

Use when you want:

```text
Overleaf → normal repo manuscript directory
```

If Overleaf contains changes, they are committed locally as one ordinary commit:

```text
Sync Overleaf changes (<remote-sha>)
```

That commit can then be pushed to GitHub normally.

## Push only

```powershell
.\sync_overleaf.ps1 push
```

Use when you know Overleaf has no unimported edits and want:

```text
normal repo manuscript directory → Overleaf
```

The script refuses to overwrite unimported Overleaf changes.

# Optional GitHub Actions bridge

Use this when GitHub should automatically mirror manuscript commits to Overleaf while retaining a safe manual reverse-sync path for Overleaf web edits.

## Behavior

A manuscript commit to the configured normal branch triggers:

```text
GitHub manuscript push
→ fetch sync marker and Overleaf
→ import any already-existing Overleaf edits first
→ verify the job still represents current GitHub main
→ project the merged manuscript subtree onto Overleaf
→ fast-forward push only
→ update the persistent Overleaf sync marker
```

An Overleaf web edit does not itself trigger GitHub. To import it, run the workflow manually:

```text
GitHub → Actions → Sync manuscript with Overleaf → Run workflow
```

The workflow then performs the same pull-first merge and commits any imported Overleaf changes to the normal GitHub branch.

Do **not** add a frequent cron schedule merely to simulate a webhook. Five-minute polling creates thousands of mostly empty workflow runs per month and is unnecessary for manuscript editing.

## 1. Add GitHub repository secrets

In the GitHub repository:

```text
Settings
→ Secrets and variables
→ Actions
→ New repository secret
```

Create:

```text
OVERLEAF_GIT_URL
OVERLEAF_GIT_TOKEN
```

`OVERLEAF_GIT_URL` should contain the Overleaf Git project URL, for example:

```text
https://git@git.overleaf.com/<PROJECT_ID>
```

`OVERLEAF_GIT_TOKEN` is the Overleaf Git authentication token.

Never commit the token and do not place it directly in a remote URL inside the workflow file. The workflow uses a temporary `GIT_ASKPASS` helper so the token does not appear in normal Git command lines or `git remote -v` output.

## 2. Allow workflow writes

In **Settings → Actions → General**, confirm the repository allows Actions and its action policy permits `actions/checkout`. The template declares `permissions: contents: write` for its GitHub token. Repository and organization policies must permit the workflow to push to both the configured main branch and the state branch. If the main branch requires a pull request and rejects direct pushes from this workflow, import Overleaf edits locally and submit them through the repository's normal pull request process. [GitHub Actions settings](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/enabling-features-for-your-repository/managing-github-actions-settings-for-a-repository).

## 3. Seed the cloud sync marker

First make sure the GitHub manuscript subtree and Overleaf project contain the **same file tree**. A safe way is to run the local helper first:

```powershell
.\sync_overleaf.ps1
```

Copy `setup_overleaf_action.ps1` into the repository root. Commit it and `overleaf-sync.json` if they are new or changed, so the working tree is clean. Then run:

```powershell
.\setup_overleaf_action.ps1
```

The setup helper:

1. fetches the configured Overleaf branch;
2. verifies that the committed normal-branch manuscript tree exactly matches the current Overleaf root tree;
3. creates or updates the internal `overleaf-sync-state` branch;
4. writes the current Overleaf commit SHA to `.overleaf-sync-state`;
5. pushes that state branch to GitHub.

If the trees do not match, it stops rather than guessing which side is authoritative.

## 4. Install the workflow template

Copy:

```text
sync-overleaf-action.yml.example
```

to:

```text
.github/workflows/sync-overleaf.yml
```

Before committing it, edit the `push` trigger at the top so the branch and path match `overleaf-sync.json`.

Example:

```yaml
on:
  push:
    branches:
      - main
    paths:
      - "path/to/self_contained_manuscript/**"
  workflow_dispatch:
```

The runtime portion of the workflow reads the remaining settings from `overleaf-sync.json`.

The template uses `actions/checkout@v7`, avoiding the deprecated Node.js 20 runtime used by older `checkout@v4` workflows.

## 5. Commit the workflow

Commit and push:

```powershell
git add .github/workflows/sync-overleaf.yml
git commit -m "Add safe Overleaf GitHub sync"
git push origin main
```

Use the actual configured GitHub branch in the push command. For **Run workflow** to appear, the workflow file must also be on the repository's default branch. A commit that adds only the workflow file does not trigger the manuscript path filter. [Run a GitHub workflow manually](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/manually-run-a-workflow).

## 6. Test GitHub → Overleaf

Make one harmless manuscript edit, commit it to the configured normal branch, and push.

The workflow should run automatically. A successful run should include steps equivalent to:

```text
Fetch sync state and Overleaf
Ensure this job still represents current GitHub main
Export merged manuscript and push to Overleaf
Record successfully incorporated Overleaf head
```

## 7. Test Overleaf → GitHub

Make one harmless Overleaf web edit, save it, then manually run:

```text
Actions
→ Sync manuscript with Overleaf
→ Run workflow
```

The workflow should additionally run:

```text
Import Overleaf changes into GitHub main
```

and create a commit similar to:

```text
Sync Overleaf changes (<remote-sha>)
```

The imported edit should then appear on the normal GitHub branch.

# Cloud sync-state branch

The GitHub Actions runner is ephemeral, so a local-only ref cannot survive between workflow runs. The cloud bridge therefore stores the last incorporated Overleaf SHA on a dedicated branch such as:

```text
overleaf-sync-state
```

This branch is **not a working branch**.

The mental model is:

```text
main
= full research repository and the only normal working branch

overleaf-sync-state
= tiny internal synchronization ledger
```

Do not develop on `overleaf-sync-state`, merge it into `main`, or manually edit its marker file.

The state branch answers one question only:

> Which Overleaf commit has already been incorporated into GitHub?

# Conflict and race behavior

## Different regions changed on both sides

The pull-first workflow constructs the Overleaf delta since the last sync marker and applies it to the current GitHub manuscript with:

```text
git apply --3way
```

If the edits touch independent regions, Git normally merges them automatically.

## Same lines changed incompatibly

The workflow stops and does not force either side.

The local helper is the preferred recovery tool because it leaves the normal worktree in Git's standard conflict state, which can be resolved in VS Code's Merge Editor.

Never resolve a real conflict by force-pushing Overleaf.

## Concurrent GitHub edit during a workflow

Before pushing to Overleaf, the Action fetches the normal branch again and verifies that its `HEAD` is still the current remote branch head.

If GitHub advanced while the job was running, the job stops instead of sending a stale manuscript to Overleaf.

## Concurrent Overleaf edit during a workflow

The Overleaf push is a normal fast-forward push. If Overleaf advances after the Action fetched it, the push is rejected naturally. Run the workflow again so the new web edit is imported first.

## Concurrency

The workflow uses a single synchronization concurrency group with `cancel-in-progress: false`, so overlapping manual and push-triggered sync runs queue rather than racing each other.

# Local and cloud bridge together

The local helper remains useful even after enabling the GitHub Action.

Recommended roles:

```text
GitHub manuscript commit → Overleaf
    normally handled automatically by the Action

Overleaf web edit → GitHub
    normally handled by manual Run workflow

real merge conflict / recovery / new machine diagnostics
    handled with sync_overleaf.ps1 locally
```

If a local sync has already moved Overleaf and GitHub to the same manuscript tree before the Action runs, the cloud workflow should treat that tree as already incorporated rather than force another content change.

On a new computer, remember that the GitHub clone contains neither the local `overleaf` remote nor the local `refs/overleaf-sync/...` marker. Add the remote again. The local helper can recover its own marker from matching history when possible. The cloud `overleaf-sync-state` branch remains on GitHub and is unaffected by changing computers.

# PowerShell notes

Prefer single-line commands.

Bash examples using `\` for line continuation do not translate directly to Windows PowerShell. PowerShell uses a backtick for continuation, but single-line Git commands are less error-prone.

Avoid PowerShell `>` redirection for binary Git patches in Windows PowerShell 5.1. The helper deliberately uses Git's own `--output=<file>` option so committed PDF figures are not corrupted by shell text encoding.

# What should and should not be on Overleaf

Good candidates:

- `.tex`
- `.bib`
- `.cls`
- `.sty`
- `.bst`
- committed PDF/PNG/JPG figures
- small manuscript-specific data files

Usually keep only in the main GitHub repo:

- progress reports
- research notes
- experiment code
- large datasets
- temporary downloads
- unrelated papers/projects
- generated build clutter

If figures are generated by Python, commit the final figure files that Overleaf needs. Overleaf can compile the LaTeX without needing to run the figure-generation script.

# Mental model

```text
origin/main
= full project on GitHub

overleaf/main
= independent Overleaf Git repository containing only the manuscript root

sync_overleaf.ps1
= explicit local projection + bidirectional merge bridge

GitHub Action
= automatic GitHub→Overleaf projection plus manually triggered pull-first reverse sync

overleaf-sync-state
= persistent cloud marker for the last incorporated Overleaf commit
```

There is no requirement for GitHub to display a special subtree project. The manuscript remains an ordinary directory on GitHub.

# Safety rules

1. Work on the configured normal branch, normally `main`.
2. Run the local helper from a clean worktree.
3. Default local mode is `sync`, which pulls before pushing.
4. Never force-push Overleaf.
5. Do not routinely use `git subtree split --rejoin`.
6. Use local `init` only for a new Overleaf project that you intentionally want to populate from the local manuscript.
7. Treat `overleaf-sync-state` as internal metadata, not a development branch.
8. If the helper or Action reports a real conflict, stale branch, rewritten Overleaf history, or missing common baseline, inspect the histories instead of overriding the safety check.
9. Keep the manuscript directory self-contained enough for Overleaf cloud compilation.
10. Do not add aggressive cron polling merely to make Overleaf web edits appear event-driven.
11. Never share or commit the Overleaf Git authentication token.
