param(
    [ValidateSet("sync", "pull", "push", "init")]
    [string]$Mode = "sync",

    [string]$Config = "overleaf-sync.json"
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"


function Run-Git {
    param([string[]]$Command)

    & git @Command
    if ($LASTEXITCODE -ne 0) {
        throw "git $($Command -join ' ') failed with exit code $LASTEXITCODE."
    }
}


function Read-Git {
    param([string[]]$Command)

    $Output = & git @Command
    if ($LASTEXITCODE -ne 0) {
        throw "git $($Command -join ' ') failed with exit code $LASTEXITCODE."
    }

    return (($Output -join "`n").Trim())
}


function Test-GitRef {
    param([string]$Ref)

    & git show-ref --verify --quiet $Ref
    if ($LASTEXITCODE -eq 0) { return $true }
    if ($LASTEXITCODE -eq 1) { return $false }

    throw "git show-ref failed with exit code $LASTEXITCODE."
}


function Test-Ancestor {
    param(
        [string]$Older,
        [string]$Newer
    )

    & git merge-base --is-ancestor $Older $Newer
    if ($LASTEXITCODE -eq 0) { return $true }
    if ($LASTEXITCODE -eq 1) { return $false }

    throw "git merge-base failed with exit code $LASTEXITCODE."
}


function Assert-BranchAndClean {
    $Branch = Read-Git -Command @("symbolic-ref", "--quiet", "--short", "HEAD")
    if ($Branch -ne $MainBranch) {
        throw "Run this script while the repository is checked out on '$MainBranch'. Current branch: '$Branch'."
    }

    $Status = Read-Git -Command @("status", "--porcelain")
    if (-not [string]::IsNullOrWhiteSpace($Status)) {
        throw "Working tree is not clean. Commit or stash your changes before syncing Overleaf."
    }
}


function Fetch-Overleaf {
    Write-Host "[Overleaf] Fetching $Remote/$RemoteBranch..."
    Run-Git -Command @("fetch", $Remote, $RemoteBranch)
}


function Ensure-StateRef {
    if (Test-GitRef -Ref $StateRef) {
        return
    }

    # This supports installing the helper after an Overleaf project was already
    # seeded and possibly edited. Find the newest remote ancestor whose root
    # tree exactly equals the current manuscript subtree on the normal branch.
    $MainTree  = Read-Git -Command @("rev-parse", "${MainBranch}:$Prefix")
    $RemoteSha = Read-Git -Command @("rev-parse", $RemoteRef)

    Write-Host "[Overleaf] Initializing local sync marker..."
    Write-Host "[Overleaf] Searching Overleaf history for a common manuscript baseline..."

    $History = & git rev-list $RemoteRef
    if ($LASTEXITCODE -ne 0) {
        throw "git rev-list $RemoteRef failed with exit code $LASTEXITCODE."
    }

    $MatchedSha = $null

    foreach ($CommitShaRaw in $History) {
        $CommitSha = $CommitShaRaw.Trim()
        if ([string]::IsNullOrWhiteSpace($CommitSha)) {
            continue
        }

        $TreeSha = & git rev-parse "${CommitSha}^{tree}"
        if ($LASTEXITCODE -ne 0) {
            throw "git rev-parse ${CommitSha}^{tree} failed with exit code $LASTEXITCODE."
        }

        if ($TreeSha.Trim() -eq $MainTree) {
            $MatchedSha = $CommitSha
            break
        }
    }

    if ($null -eq $MatchedSha) {
        throw @"
Cannot initialize Overleaf sync state automatically.

No commit in $RemoteRef has a complete file tree identical to:
    ${MainBranch}:$Prefix

For a brand-new blank Overleaf project, run:
    .\sync_overleaf.ps1 init

Use 'init' only when you intentionally want the local manuscript directory
to become the contents of that new Overleaf project. No force push is used.
"@
    }

    Run-Git -Command @("update-ref", $StateRef, $MatchedSha)

    $ShortMatched = $MatchedSha.Substring(0, 7)
    if ($MatchedSha -eq $RemoteSha) {
        Write-Host "[Overleaf] Initialized sync marker at current remote commit $ShortMatched."
    }
    else {
        $AheadCount = Read-Git -Command @("rev-list", "--count", "$MatchedSha..$RemoteRef")
        Write-Host "[Overleaf] Found common manuscript baseline at $ShortMatched."
        Write-Host "[Overleaf] Overleaf is $AheadCount commit(s) ahead; importing those changes next."
    }
}


function Initialize-OverleafFromMain {
    if (Test-GitRef -Ref $StateRef) {
        throw @"
A local Overleaf sync marker already exists:
    $StateRef

This repository appears to have been initialized already.
Use sync/pull/push instead of init.
"@
    }

    Fetch-Overleaf

    # Verify the local manuscript directory exists as a Git tree.
    $null = Read-Git -Command @("rev-parse", "${MainBranch}:$Prefix")

    $RemoteSha = Read-Git -Command @("rev-parse", $RemoteRef)
    $TempWorktree = Join-Path $env:TEMP ("overleaf-init-" + [Guid]::NewGuid().ToString("N"))

    Write-Host "[Overleaf] Initializing project from '$Prefix'..."
    Write-Host "[Overleaf] Existing remote history is preserved; no force push will be used."

    try {
        Run-Git -Command @("worktree", "add", "--detach", "--quiet", $TempWorktree, $RemoteSha)

        # Replace the remote project's root tree with the selected local subtree.
        Run-Git -Command @("-C", $TempWorktree, "read-tree", "--reset", "-u", "${MainBranch}:$Prefix")
        Run-Git -Command @("-C", $TempWorktree, "add", "-A")

        $Status = Read-Git -Command @("-C", $TempWorktree, "status", "--porcelain")

        if (-not [string]::IsNullOrWhiteSpace($Status)) {
            $MainShort = Read-Git -Command @("rev-parse", "--short", $MainBranch)
            Run-Git -Command @(
                "-C",
                $TempWorktree,
                "commit",
                "-m",
                "Initialize Overleaf from $MainBranch ($MainShort)"
            )

            Write-Host "[Overleaf] Pushing initialization commit..."
            & git -C $TempWorktree push $Remote "HEAD:$RemoteBranch"
            if ($LASTEXITCODE -ne 0) {
                throw @"
Overleaf rejected the initialization push.
No force push was attempted. The remote may have changed concurrently.
Fetch/review the remote and retry when appropriate.
"@
            }
        }
        else {
            Write-Host "[Overleaf] Remote project already has the same file tree."
        }
    }
    finally {
        if (Test-Path $TempWorktree) {
            & git worktree remove --force $TempWorktree | Out-Null
        }
    }

    Fetch-Overleaf
    $NewRemoteSha = Read-Git -Command @("rev-parse", $RemoteRef)
    Run-Git -Command @("update-ref", $StateRef, $NewRemoteSha)

    Write-Host "[Overleaf] Initialization complete."
}


function Pull-OverleafIntoMain {
    Fetch-Overleaf
    Ensure-StateRef

    $LastSha   = Read-Git -Command @("rev-parse", $StateRef)
    $RemoteSha = Read-Git -Command @("rev-parse", $RemoteRef)

    if ($LastSha -eq $RemoteSha) {
        Write-Host "[Overleaf] No new web-side changes to pull."
        return
    }

    if (-not (Test-Ancestor -Older $LastSha -Newer $RemoteSha)) {
        throw @"
Overleaf history is not a fast-forward from the last imported state.
Refusing to guess, rewrite history, or force-push.
"@
    }

    $PatchPath = Join-Path $env:TEMP ("overleaf-pull-" + [Guid]::NewGuid().ToString("N") + ".patch")

    try {
        # Let Git write the patch directly. Do not use PowerShell redirection:
        # Windows PowerShell 5.1 may alter encoding, which is unsafe for binary
        # patches such as committed PDF figures.
        Run-Git -Command @(
            "diff",
            "--binary",
            "--full-index",
            "--output=$PatchPath",
            $LastSha,
            $RemoteSha,
            "--",
            "."
        )

        if ((Get-Item $PatchPath).Length -eq 0) {
            Run-Git -Command @("update-ref", $StateRef, $RemoteSha)
            Write-Host "[Overleaf] Remote history advanced, but its file tree did not change."
            return
        }

        Write-Host "[Overleaf] Applying web-side changes into '$Prefix'..."

        & git apply --3way --index "--directory=$Prefix" $PatchPath
        if ($LASTEXITCODE -ne 0) {
            Write-Host ""
            Write-Host "A real edit conflict occurred."
            Write-Host "The normal branch has been left in Git's conflict state."
            Write-Host "Resolve with VS Code's Merge Editor, stage the resolved files, and commit."
            Write-Host "Then mark the imported Overleaf commit with:"
            Write-Host "    git update-ref $StateRef $RemoteSha"
            throw "Overleaf changes could not be merged automatically."
        }

        & git diff --cached --quiet
        $DiffCode = $LASTEXITCODE

        if ($DiffCode -eq 1) {
            $ShortRemote = $RemoteSha.Substring(0, 7)
            Run-Git -Command @("commit", "-m", "Sync Overleaf changes ($ShortRemote)")
            Write-Host "[Overleaf] Imported web-side changes as one normal $MainBranch commit."
        }
        elseif ($DiffCode -ne 0) {
            throw "git diff --cached --quiet failed with exit code $DiffCode."
        }

        Run-Git -Command @("update-ref", $StateRef, $RemoteSha)
    }
    finally {
        if (Test-Path $PatchPath) {
            Remove-Item -Force $PatchPath
        }
    }
}


function Push-MainToOverleaf {
    Fetch-Overleaf
    Ensure-StateRef

    $StateSha  = Read-Git -Command @("rev-parse", $StateRef)
    $RemoteSha = Read-Git -Command @("rev-parse", $RemoteRef)

    # Never overwrite unimported collaborator/web edits.
    if ($StateSha -ne $RemoteSha) {
        throw "Overleaf has changes not yet imported. Run '.\sync_overleaf.ps1 pull' first, or simply run '.\sync_overleaf.ps1'."
    }

    $MainTree   = Read-Git -Command @("rev-parse", "${MainBranch}:$Prefix")
    $RemoteTree = Read-Git -Command @("rev-parse", "${RemoteRef}^{tree}")

    if ($MainTree -eq $RemoteTree) {
        Write-Host "[Overleaf] Local manuscript and Overleaf already contain the same files."
        return
    }

    # Use a disposable detached worktree based exactly on current Overleaf HEAD.
    # The user's VS Code worktree remains on the normal branch throughout.
    $TempWorktree = Join-Path $env:TEMP ("overleaf-push-" + [Guid]::NewGuid().ToString("N"))

    try {
        Run-Git -Command @("worktree", "add", "--detach", "--quiet", $TempWorktree, $RemoteRef)

        # Replace remote-root contents with the selected local manuscript tree.
        Run-Git -Command @("-C", $TempWorktree, "read-tree", "--reset", "-u", "${MainBranch}:$Prefix")
        Run-Git -Command @("-C", $TempWorktree, "add", "-A")

        $Status = Read-Git -Command @("-C", $TempWorktree, "status", "--porcelain")
        if ([string]::IsNullOrWhiteSpace($Status)) {
            Write-Host "[Overleaf] Nothing to push."
            return
        }

        $MainShort = Read-Git -Command @("rev-parse", "--short", $MainBranch)
        Run-Git -Command @(
            "-C",
            $TempWorktree,
            "commit",
            "-m",
            "Sync manuscript from $MainBranch ($MainShort)"
        )

        Write-Host "[Overleaf] Pushing manuscript..."
        & git -C $TempWorktree push $Remote "HEAD:$RemoteBranch"
        if ($LASTEXITCODE -ne 0) {
            throw @"
Overleaf rejected the push. It may have changed while this script was running.
No force push was attempted. Run the sync script again.
"@
        }
    }
    finally {
        if (Test-Path $TempWorktree) {
            & git worktree remove --force $TempWorktree | Out-Null
        }
    }

    Fetch-Overleaf
    $NewRemoteSha = Read-Git -Command @("rev-parse", $RemoteRef)
    Run-Git -Command @("update-ref", $StateRef, $NewRemoteSha)

    Write-Host "[Overleaf] Push complete."
}


$StartDir = Get-Location

try {
    $RepoRoot = Read-Git -Command @("rev-parse", "--show-toplevel")
    Set-Location $RepoRoot

    $ConfigPath = Join-Path $RepoRoot $Config
    if (-not (Test-Path $ConfigPath)) {
        throw @"
Missing configuration file:
    $ConfigPath

Copy 'overleaf-sync.example.json' to 'overleaf-sync.json' and edit it for this repository.
"@
    }

    $Settings = Get-Content -Raw -Path $ConfigPath | ConvertFrom-Json

    $MainBranch   = [string]$Settings.mainBranch
    $Prefix       = ([string]$Settings.prefix).TrimEnd("/", "\")
    $Remote       = [string]$Settings.remote
    $RemoteBranch = [string]$Settings.remoteBranch

    if ([string]::IsNullOrWhiteSpace($MainBranch) -or
        [string]::IsNullOrWhiteSpace($Prefix) -or
        [string]::IsNullOrWhiteSpace($Remote) -or
        [string]::IsNullOrWhiteSpace($RemoteBranch)) {
        throw "Config fields mainBranch, prefix, remote, and remoteBranch must all be non-empty."
    }

    $RemoteRef = "$Remote/$RemoteBranch"

    # Separate state marker per remote + branch + manuscript path, sanitized
    # into a valid local ref component.
    $StateKey = "$Remote-$RemoteBranch-$Prefix" -replace '[^A-Za-z0-9._/-]', '-'
    $StateKey = $StateKey -replace '/', '-'
    $StateRef = "refs/overleaf-sync/$StateKey"

    Assert-BranchAndClean

    switch ($Mode) {
        "init" {
            Initialize-OverleafFromMain
        }

        "pull" {
            Pull-OverleafIntoMain
        }

        "push" {
            Push-MainToOverleaf
        }

        "sync" {
            # Always pull first so collaborator/web edits cannot be silently
            # overwritten by a local manuscript update.
            Pull-OverleafIntoMain

            # Pull may have created one ordinary commit; the worktree is clean.
            Assert-BranchAndClean
            Push-MainToOverleaf
        }
    }

    Write-Host ""
    Write-Host "Done. Current branch is still '$MainBranch'."
}
finally {
    Set-Location $StartDir
}
