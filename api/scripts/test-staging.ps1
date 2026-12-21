# Run in Windows PowerShell under the account that initialized staging.
[CmdletBinding()]
param([switch]$Email)
$ErrorActionPreference = 'Stop'
$previousToken = $env:DEMLX_TEST_TOKEN
Push-Location -LiteralPath (Join-Path $PSScriptRoot '..')
try {
    $cfg = Get-Content -LiteralPath wrangler.jsonc -Raw | ConvertFrom-Json
    if ($cfg.env.staging.name -ne 'demlx-staging' -or $cfg.env.staging.d1_databases[0].database_id -ne '73b718ea-7036-42ed-8706-c5a35860deba') { throw 'Expected DEMLX staging configuration' }
    $path = Join-Path $env:LOCALAPPDATA 'DEMLX\staging.dpapi'
    $protected = ConvertTo-SecureString ([IO.File]::ReadAllText($path))
    $token = [Net.NetworkCredential]::new('staging',$protected).Password
    if ($token.Length -ne 64) { throw 'Invalid tester token' }
    $origin = 'https://demlx-staging.demlx-api.workers.dev'
    if ($Email) {
        $inbox = Read-Host 'Enter your verified staging test email to receive one code'
        if (!$inbox) { throw 'Test inbox required' }
        $headers = @{Authorization = 'Bearer ' + $token; Origin = $origin}
        $argsRequest = @{Method='POST'; Headers=$headers; ContentType='application/json'; MaximumRedirection=0; TimeoutSec=30}
        $request = Invoke-RestMethod @argsRequest -Uri "$origin/api/v1/auth/request" -Body (@{email=$inbox} | ConvertTo-Json)
        $secret = Read-Host 'Eight-digit code (hidden)' -AsSecureString
        $payload = @{challengeId=$request.challengeId; code=[Net.NetworkCredential]::new('code',$secret).Password}
        try {
            $session = Invoke-RestMethod @argsRequest -Uri "$origin/api/v1/auth/verify" -Body ($payload | ConvertTo-Json) -SessionVariable browser
            if (!$session.verified) {throw 'Verification failed'}
            Invoke-RestMethod @argsRequest -Uri "$origin/api/v1/auth/logout" -WebSession $browser -Body '{}' | Out-Null
            Write-Output 'PASS verified email, session and logout'
        } catch {
            if ($_.ErrorDetails.Message -match 'registration_required_or_disabled') {
                Write-Output 'PASS email ownership verified. This inbox needs registration or is disabled. No account created.'
            } else { throw 'Email verification or session check failed.' }
        }
    } else {
        $env:DEMLX_TEST_TOKEN=$token
        node scripts/staging-smoke.mjs
        if ($LASTEXITCODE -ne 0) {throw 'Staging smoke tests failed'}
    }
} finally {
    $env:DEMLX_TEST_TOKEN = $previousToken
    Pop-Location
}
