# Build only the reviewed frontend Git object. Do not check out another branch.
[CmdletBinding()]
param()
$ErrorActionPreference = 'Stop'
$commit = 'fb6a057bce84fda4d14d3d4258cda0ac09a1a1e7'
$siteKey = '0x4AAAAAAG9KjETrOv48YmgZ' # public site key, staging only
Push-Location -LiteralPath (Join-Path $PSScriptRoot '..')
try {
    if ((git branch --show-current) -ne 'backend') { throw 'Use the backend worktree' }
    $api = (Get-Location).Path
    $work = Join-Path $api ".wrangler\frontend-$commit"
    $archive = Join-Path $work 'frontend.zip'
    New-Item -ItemType Directory -Force -Path $work | Out-Null
    git diff --exit-code HEAD $commit -- ../web/public/data
    if ($LASTEXITCODE -ne 0) { throw 'Review the library revision before building' }
    git -C .. archive --format=zip --output=$archive $commit web
    if ($LASTEXITCODE -ne 0) { throw 'Fetch origin/frontend before building' }
    Expand-Archive -LiteralPath $archive -DestinationPath $work -Force
    $web = Join-Path $work 'web'
    if (Get-ChildItem -LiteralPath $web -Force -Filter '.env*') { throw 'Unexpected frontend environment' }
    # Filter the defunct email link only from this disposable archive.
    $contact = Join-Path $web 'src\features\home\ContactSection.tsx'
    $source = [IO.File]::ReadAllText($contact)
    if ($source.Contains('contact@demlx.dev')) {
        $source = $source -replace '(?m)^const EMAIL = .*contact@demlx\.dev.*$', ''
        $source = $source -replace '(?s)<div>\s*<dt>\{c.emailLabel\}</dt>\s*<dd><a href=\{[^<]+</a></dd>\s*</div>', ''
        if ($source -cmatch '\bEMAIL\b') {throw 'Review contact markup before upload'}
        [IO.File]::WriteAllText($contact,$source,[Text.UTF8Encoding]::new($false))
    }
    Push-Location -LiteralPath $web
    try {
        $existing = @(Get-ChildItem Env: | Where-Object { $_.Name -like 'VITE_*' })
        foreach ($item in $existing) { Remove-Item -LiteralPath ('Env:' + $item.Name) }
        $env:VITE_TURNSTILE_SITE_KEY = $siteKey
        $env:VITE_CONTACT_FORM = 'on'
        $env:VITE_AUTH_API = 'on'
        npm.cmd ci --ignore-scripts --prefer-offline --no-fund --no-audit
        if ($LASTEXITCODE -ne 0) { throw 'Frontend dependencies failed' }
        npm.cmd run build
        if ($LASTEXITCODE -ne 0) { throw 'Frontend compilation failed' }
    } finally {
        Remove-Item Env:VITE_TURNSTILE_SITE_KEY,Env:VITE_CONTACT_FORM,Env:VITE_AUTH_API -ErrorAction SilentlyContinue
        foreach ($item in $existing) { Set-Item -LiteralPath ('Env:' + $item.Name) -Value $item.Value }
        Pop-Location
    }
    node scripts/assets.mjs (Join-Path $web 'dist')
    if ($LASTEXITCODE -ne 0) { throw 'Asset filtering failed' }
    $files = Get-ChildItem -LiteralPath '.\site\assets' -Filter '*.js' -File
    if (!(Select-String -LiteralPath $files.FullName -SimpleMatch -Pattern $siteKey -List)) { throw 'Wrong widget in staging assets' }
    if (Select-String -LiteralPath $files.FullName -Pattern '0x4[A-Za-z0-9_-]{30,}|TURNSTILE_SECRET_KEY|gsk_[a-zA-Z0-9]{16,}' -List) {
        throw 'Rejected unexpected credential material'
    }
    Write-Output "Prepared protected staging preview from frontend $commit"
} finally {
    Pop-Location
}
