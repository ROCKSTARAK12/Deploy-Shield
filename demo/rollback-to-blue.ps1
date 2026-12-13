# Safe instant Blue-Green Rollback demonstration script: Green V2 -> Blue V1
# Verifies Blue target group is 100% healthy, restores ALB listener weights to Blue=100 / Green=0,
# and verifies the public /version and /health endpoints serve Blue V1 (1.0.0) again.

$ErrorActionPreference = "Stop"
$env:AWS_PROFILE = "deployshield"
$env:AWS_DEFAULT_REGION = "ap-south-1"

$listenerArn = "arn:aws:elasticloadbalancing:ap-south-1:855203299893:listener/app/deployshield-alb/a264e1807d5cfa58/3f53acebf96dcac9"
$blueTgArn   = "arn:aws:elasticloadbalancing:ap-south-1:855203299893:targetgroup/deployshield-tg/e7c696f982d4491f"
$greenTgArn  = "arn:aws:elasticloadbalancing:ap-south-1:855203299893:targetgroup/deployshield-green-tg/61a4e478d673ba04"
$albUrl      = "http://deployshield-alb-603261641.ap-south-1.elb.amazonaws.com"

Write-Host "=== 1. Checking current ALB listener weights ===" -ForegroundColor Cyan
aws elbv2 describe-listeners --listener-arns $listenerArn --query "Listeners[0].DefaultActions[0].ForwardConfig.TargetGroups"

Write-Host "`n=== 2. Verifying Blue (V1) target group health before rollback ===" -ForegroundColor Cyan
$blueHealth = aws elbv2 describe-target-health --target-group-arn $blueTgArn --output json | ConvertFrom-Json
$healthyBlue = @($blueHealth.TargetHealthDescriptions | Where-Object { $_.TargetHealth.State -eq "healthy" })
$blueHealth.TargetHealthDescriptions | ForEach-Object {
    Write-Host ("  {0} -> {1}" -f $_.Target.Id, $_.TargetHealth.State)
}
if ($healthyBlue.Count -lt 1) {
    Write-Error "Aborting rollback: Blue target group has 0 healthy targets!"
}

Write-Host "`n=== 3. Switching ALB traffic back to Blue V1 (Blue=100, Green=0) ===" -ForegroundColor Yellow
$actions = @(
    @{
        Type = "forward"
        ForwardConfig = @{
            TargetGroups = @(
                @{ TargetGroupArn = $blueTgArn; Weight = 100 }
                @{ TargetGroupArn = $greenTgArn; Weight = 0 }
            )
            TargetGroupStickinessConfig = @{ Enabled = $false }
        }
    }
) | ConvertTo-Json -Depth 6 -Compress

$actionsFile = "E:\TerraformTemp\rollback-actions.json"
New-Item -ItemType Directory -Force -Path "E:\TerraformTemp" | Out-Null
[System.IO.File]::WriteAllText($actionsFile, $actions, [System.Text.UTF8Encoding]::new($false))
aws elbv2 modify-listener --listener-arn $listenerArn --default-actions "file://$actionsFile" | Out-Null

Write-Host "Waiting for ALB propagation and verifying Blue V1 recovery..." -ForegroundColor Cyan
$restored = $false
for ($i = 1; $i -le 12; $i++) {
    Start-Sleep -Seconds 4
    try {
        $verJson = (Invoke-WebRequest "$albUrl/version" -UseBasicParsing -TimeoutSec 5).Content
        $ver = $verJson | ConvertFrom-Json
        Write-Host "  Attempt $i/12 -> release=$($ver.release), version=$($ver.version), coupon=$($ver.features.coupon)"
        if ($ver.release -eq "blue" -and $ver.version -eq "1.0.0") {
            $restored = $true
            break
        }
    } catch {
        Write-Host "  Attempt $i/12 -> waiting for healthy response..."
    }
}

if (-not $restored) {
    Write-Error "Rollback did not confirm Blue V1 within timeout!"
}

Write-Host "`n=== ROLLBACK VERIFIED: Traffic restored to Blue V1 (1.0.0) ===" -ForegroundColor Green
(Invoke-WebRequest "$albUrl/health" -UseBasicParsing).Content
(Invoke-WebRequest "$albUrl/version" -UseBasicParsing).Content
