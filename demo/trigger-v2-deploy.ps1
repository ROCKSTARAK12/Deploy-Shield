# Triggers the live V2.0.0 (SAVE10) deployment during the viva demonstration.
# Fast-forwards main to origin/release/v2-save10 and pushes to origin/main,
# triggering .github/workflows/deploy.yml to deploy V2 to standby Green and switch ALB 100/0.

$ErrorActionPreference = "Stop"
Set-Location "E:\DevOps\DeployShield"

$branch = (git rev-parse --abbrev-ref HEAD).Trim()
if ($branch -ne "main") {
    git checkout main
}

Write-Host "Current main commit (V1.0.0):" -ForegroundColor Cyan
git log -1 --oneline

Write-Host "`nMerging prepared V2.0.0 (SAVE10) release branch into main..." -ForegroundColor Cyan
git fetch origin
git merge --ff-only origin/release/v2-save10

Write-Host "Pushing V2.0.0 to origin/main to trigger GitHub Actions Blue -> Green deployment..." -ForegroundColor Green
git push origin main

$newSha = (git rev-parse --short HEAD).Trim()
Write-Host "`nTriggered! Commit SHA: $newSha" -ForegroundColor Green
Write-Host "Open GitHub Actions: https://github.com/ROCKSTARAK12/Deploy-Shield/actions" -ForegroundColor Yellow

# Poll GitHub Actions run status live in terminal
$credLines = "protocol=https`nhost=github.com`n`n" | git credential fill
$pw = (($credLines | Where-Object { $_ -like "password=*" } | Select-Object -First 1) -replace "^password=", "")
if ($pw) {
    $headers = @{ Authorization = "Bearer $pw"; "User-Agent" = "DeployShield-Demo"; Accept = "application/vnd.github+json" }
    Start-Sleep -Seconds 5
    $run = $null
    for ($i = 0; $i -lt 12; $i++) {
        $runs = Invoke-RestMethod "https://api.github.com/repos/ROCKSTARAK12/Deploy-Shield/actions/runs?per_page=5" -Headers $headers
        $run = $runs.workflow_runs | Where-Object { $_.head_sha -like "$newSha*" } | Select-Object -First 1
        if ($run) { break }
        Start-Sleep -Seconds 3
    }
    if ($run) {
        Write-Host "Live Run URL: $($run.html_url)" -ForegroundColor Cyan
        for ($p = 0; $p -lt 60; $p++) {
            $r = Invoke-RestMethod "https://api.github.com/repos/ROCKSTARAK12/Deploy-Shield/actions/runs/$($run.id)" -Headers $headers
            Write-Host "[$(Get-Date -Format 'HH:mm:ss')] Status: $($r.status) | Conclusion: $($r.conclusion)"
            if ($r.status -eq "completed") { break }
            Start-Sleep -Seconds 6
        }
    }
}

Write-Host "`n=== Public ALB Verification After Deployment ===" -ForegroundColor Cyan
(Invoke-WebRequest "http://deployshield-alb-603261641.ap-south-1.elb.amazonaws.com/version" -UseBasicParsing).Content
(Invoke-WebRequest "http://deployshield-alb-603261641.ap-south-1.elb.amazonaws.com/health" -UseBasicParsing).Content
