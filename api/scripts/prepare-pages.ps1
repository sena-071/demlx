$ErrorActionPreference='Stop'
Push-Location -LiteralPath (Join-Path $PSScriptRoot '..')
try {
    if ((git branch --show-current) -ne 'backend') {throw 'Use backend'}
    $dist = Join-Path (Get-Location).Path '.wrangler\pages'
    # Keep old bundles outside the next upload. Never merge a stale JS chunk.
    $parent = Get-Item -LiteralPath (Split-Path -Parent $dist) -Force
    if ($parent.Attributes -band [IO.FileAttributes]::ReparsePoint) {throw 'Unexpected staging directory'}
    if (Test-Path -LiteralPath $dist) {
        $old = Get-Item -LiteralPath $dist -Force
        if (!$old.PSIsContainer -or ($old.Attributes -band [IO.FileAttributes]::ReparsePoint) -or
            (Resolve-Path -LiteralPath $dist).Path -ne $dist -or $old.Parent.FullName -ne $parent.FullName) {
            throw 'Unexpected preview output path'
        }
        Rename-Item -LiteralPath $dist -NewName ('pages-previous-'+[guid]::NewGuid().ToString('N'))
    }
    New-Item -ItemType Directory -Path $dist | Out-Null
    foreach ($path in @('index.html','assets','brand','data','favicon.png','_headers')) {
        Copy-Item -LiteralPath (Join-Path 'site' $path) -Destination $dist -Recurse
    }
    Copy-Item -LiteralPath preview/gateway.js -Destination (Join-Path $dist '_worker.js')
    Copy-Item -LiteralPath preview/routes.json -Destination (Join-Path $dist '_routes.json')
    $js = Get-ChildItem -LiteralPath (Join-Path $dist 'assets') -Filter '*.js' -File
    if (!(Select-String -LiteralPath $js.FullName -SimpleMatch -Pattern '0x4AAAAAAG9KjETrOv48YmgZ' -List)) { throw 'Wrong Turnstile site key' }
    if (Select-String -LiteralPath $js.FullName -Pattern 'contact@demlx\.dev|0x4[A-Za-z0-9_-]{30,}|TURNSTILE_SECRET_KEY|gsk_[a-zA-Z0-9]{16,}' -List) {throw 'Unexpected private data or unavailable contact address'}
} finally { Pop-Location }
