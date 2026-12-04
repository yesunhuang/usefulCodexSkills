param(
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

function Test-RemoteBranch {
    param(
        [string]$RemoteName,
        [string]$BranchName
    )

    & git ls-remote --exit-code --heads $RemoteName $BranchName *> $null
    if ($LASTEXITCODE -eq 0) { return $true }
    if ($LASTEXITCODE -eq 2) { return $false }

    throw "git ls-remote failed with exit code $LASTEXITCODE."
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

Copy 'overleaf-sync.example.json' to 'overleaf-sync.json' and edit it first.
"@
    }

    $Settings = Get-Content -Raw -Path $ConfigPath | ConvertFrom-Json

    $MainBranch   = [string]$Settings.mainBranch
    $Prefix       = ([string]$Settings.prefix).TrimEnd("/", "\")
    $Remote       = [string]$Settings.remote
    $RemoteBranch = [string]$Settings.remoteBranch

    $StateBranch = "overleaf-sync-state"
    if ($null -ne $Settings.PSObject.Properties["actionStateBranch"] -and
        -not [string]::IsNullOrWhiteSpace([string]$Settings.actionStateBranch)) {
        $StateBranch = [string]$Settings.actionStateBranch
    }

    $StateFile = ".overleaf-sync-state"
    if ($null -ne $Settings.PSObject.Properties["actionStateFile"] -and
        -not [string]::IsNullOrWhiteSpace([string]$Settings.actionStateFile)) {
        $StateFile = [string]$Settings.actionStateFile
    }

    $CurrentBranch = Read-Git -Command @("symbolic-ref", "--quiet", "--short", "HEAD")
    if ($CurrentBranch -ne $MainBranch) {
        throw "Run this setup while checked out on '$MainBranch'. Current branch: '$CurrentBranch'."
    }

    $Status = Read-Git -Command @("status", "--porcelain")
    if (-not [string]::IsNullOrWhiteSpace($Status)) {
        throw "Working tree is not clean. Commit or stash changes before seeding the Action sync state."
    }

    Write-Host "[Overleaf Action] Fetching $Remote/$RemoteBranch..."
    Run-Git -Command @("fetch", $Remote, $RemoteBranch)

    $RemoteRef  = "$Remote/$RemoteBranch"
    $RemoteSha  = Read-Git -Command @("rev-parse", $RemoteRef)
    $RemoteTree = Read-Git -Command @("rev-parse", "${RemoteSha}^{tree}")
    $MainTree   = Read-Git -Command @("rev-parse", "${MainBranch}:$Prefix")

    if ($MainTree -ne $RemoteTree) {
        throw @"
Cannot seed the GitHub Actions sync marker safely because the two file trees differ.

GitHub manuscript tree:
    ${MainBranch}:$Prefix

Overleaf head:
    $RemoteSha

Run '.\sync_overleaf.ps1' first, inspect the result, and retry only after the
committed manuscript subtree and Overleaf project contain the same files.
"@
    }

    $StateExists = Test-RemoteBranch -RemoteName "origin" -BranchName $StateBranch

    if ($StateExists) {
        Write-Host "[Overleaf Action] Fetching existing state branch '$StateBranch'..."
        Run-Git -Command @("fetch", "origin", "$StateBranch`:refs/remotes/origin/$StateBranch")
        $BaseRef = "refs/remotes/origin/$StateBranch"
    }
    else {
        Write-Host "[Overleaf Action] State branch '$StateBranch' does not exist yet; creating it from '$MainBranch'."
        $BaseRef = $MainBranch
    }

    $TempWorktree = Join-Path $env:TEMP ("overleaf-action-state-" + [Guid]::NewGuid().ToString("N"))

    try {
        Run-Git -Command @("worktree", "add", "--detach", "--quiet", $TempWorktree, $BaseRef)
        Run-Git -Command @("-C", $TempWorktree, "config", "user.name", "Overleaf Sync Setup")
        Run-Git -Command @("-C", $TempWorktree, "config", "user.email", "actions@github.com")

        $StatePath = Join-Path $TempWorktree $StateFile
        $StateDir = Split-Path -Parent $StatePath
        if (-not [string]::IsNullOrWhiteSpace($StateDir) -and -not (Test-Path $StateDir)) {
            New-Item -ItemType Directory -Force -Path $StateDir | Out-Null
        }

        $Utf8NoBom = New-Object System.Text.UTF8Encoding($false)
        [System.IO.File]::WriteAllText($StatePath, "$RemoteSha`n", $Utf8NoBom)

        Run-Git -Command @("-C", $TempWorktree, "add", "--", $StateFile)

        & git -C $TempWorktree diff --cached --quiet
        $DiffCode = $LASTEXITCODE

        if ($DiffCode -eq 1) {
            $ShortRemote = $RemoteSha.Substring(0, 7)
            Run-Git -Command @("-C", $TempWorktree, "commit", "-m", "Initialize Overleaf Action sync state ($ShortRemote)")
            Run-Git -Command @("-C", $TempWorktree, "push", "origin", "HEAD:refs/heads/$StateBranch")
            Write-Host "[Overleaf Action] Recorded Overleaf head $ShortRemote on '$StateBranch'."
        }
        elseif ($DiffCode -eq 0) {
            Write-Host "[Overleaf Action] State branch already records the current Overleaf head."
        }
        else {
            throw "git diff --cached --quiet failed with exit code $DiffCode."
        }
    }
    finally {
        if (Test-Path $TempWorktree) {
            & git worktree remove --force $TempWorktree | Out-Null
        }
    }

    Write-Host ""
    Write-Host "Done. Continue normal work on '$MainBranch'. '$StateBranch' is internal sync metadata only."
}
finally {
    Set-Location $StartDir
}
