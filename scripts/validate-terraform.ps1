# Safe local checks only: never applies, plans, imports, or migrates state.
$ErrorActionPreference = 'Stop'
$repoRoot = Split-Path -Parent $PSScriptRoot
$infraPath = Join-Path $repoRoot 'infrastructure'
$oldCliConfig = $env:TF_CLI_CONFIG_FILE
try {
    $env:TF_CLI_CONFIG_FILE = Join-Path $PSScriptRoot 'terraform-direct.tfrc'
    & terraform "-chdir=$infraPath" fmt -check -recursive
    if ($LASTEXITCODE -ne 0) { throw 'Terraform formatting failed.' }
    & terraform "-chdir=$infraPath" init -backend=false -input=false -lockfile=readonly -no-color
    if ($LASTEXITCODE -ne 0) { throw 'Terraform provider initialization failed.' }
    & terraform "-chdir=$infraPath" validate -no-color
    if ($LASTEXITCODE -ne 0) { throw 'Terraform validation failed.' }
} finally {
    if ($null -eq $oldCliConfig) {
        Remove-Item Env:TF_CLI_CONFIG_FILE -ErrorAction SilentlyContinue
    } else {
        $env:TF_CLI_CONFIG_FILE = $oldCliConfig
    }
}
