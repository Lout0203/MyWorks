# probe.ps1 — sonde le MCP UEFN natif sur http://localhost:8000/mcp
#
# Usage : lancer PowerShell sur la machine ou UEFN tourne, puis :
#   powershell -ExecutionPolicy Bypass -File probe.ps1
#
# Produit sur le Bureau :
#   - uefn-mcp-dump\<Toolset>.json   (schema complet de chaque toolset)
#   - uefn-mcp-dump.zip              (archive du dossier ci-dessus)
#   - uefn-mcp-catalog.csv           (Toolset, Tool, Desc) — 381 lignes

$ErrorActionPreference = 'Stop'
$uri = 'http://localhost:8000/mcp'
$h   = @{ Accept = 'application/json, text/event-stream' }

# 1) initialize -> recupere Mcp-Session-Id
$init = '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"probe","version":"0"}}}'
$r    = Invoke-WebRequest $uri -Method Post -Body $init -ContentType 'application/json' -Headers $h -UseBasicParsing
$sid  = $r.Headers['Mcp-Session-Id']
if (-not $sid) { throw "Pas de Mcp-Session-Id dans la reponse. Le serveur ecoute-t-il ?" }
Write-Host "Session = $sid" -ForegroundColor Cyan

# 2) notifications/initialized (obligatoire)
$h2 = @{ Accept = 'application/json, text/event-stream'; 'Mcp-Session-Id' = $sid }
Invoke-WebRequest $uri -Method Post -Body '{"jsonrpc":"2.0","method":"notifications/initialized"}' `
  -ContentType 'application/json' -Headers $h2 -UseBasicParsing | Out-Null

# 3) helper generique pour appeler un tool (attention : ne PAS nommer le param $args, reserve en PS)
function Call-Tool($name, $argsHash) {
  if ($null -eq $argsHash) { $argsHash = @{} }
  $payload = @{
    jsonrpc = '2.0'
    id      = [int](Get-Random -Maximum 100000)
    method  = 'tools/call'
    params  = @{ name = $name; arguments = $argsHash }
  } | ConvertTo-Json -Depth 20 -Compress
  (Invoke-WebRequest $uri -Method Post -Body $payload -ContentType 'application/json' -Headers $h2 -UseBasicParsing).Content
}

# 4) list_toolsets (renvoie du Markdown)
$rawList = Call-Tool 'list_toolsets' @{}
$text    = ($rawList | ConvertFrom-Json).result.content[0].text
$names   = [regex]::Matches($text, '(?m)^- ([\w\.]+):') | ForEach-Object { $_.Groups[1].Value }
Write-Host "Toolsets detectes : $($names.Count)" -ForegroundColor Green

# 5) describe_toolset pour chaque, dump dans $out
$out = "$env:USERPROFILE\Desktop\uefn-mcp-dump"
New-Item -Force -ItemType Directory $out | Out-Null
Remove-Item "$out\*.json" -Force -ErrorAction SilentlyContinue

foreach ($n in $names) {
  $resp = Call-Tool 'describe_toolset' @{ toolset_name = $n }
  Set-Content "$out\$($n -replace '[^\w\.]','_').json" $resp -Encoding UTF8
  Write-Host "  ✓ $n"
}

# 6) parse (le JSON des tools est escape dans content[0].text)
$grand = New-Object System.Collections.Generic.List[object]
foreach ($f in Get-ChildItem "$out\*.json") {
  $raw   = Get-Content $f.FullName -Raw | ConvertFrom-Json
  $inner = $raw.result.content[0].text | ConvertFrom-Json
  foreach ($t in $inner.tools) {
    $desc = if ($t.description) { ($t.description -replace '\s+',' ') } else { '' }
    if ($desc.Length -gt 200) { $desc = $desc.Substring(0, 200) }
    $grand.Add([pscustomobject]@{
      Toolset = $inner.name
      Tool    = $t.name
      Desc    = $desc
    })
  }
}

# 7) resume
$grand | Group-Object Toolset |
  Select-Object @{n='Toolset';e={$_.Name}}, @{n='Tools';e={$_.Count}} |
  Sort-Object Tools -Descending | Format-Table -AutoSize

Write-Host ""
Write-Host "TOTAL = $($grand.Count) tools sur $((( $grand | Group-Object Toolset).Count)) toolsets" -ForegroundColor Green

# 8) sorties
$grand | Export-Csv "$env:USERPROFILE\Desktop\uefn-mcp-catalog.csv" -NoTypeInformation -Encoding UTF8
Compress-Archive -Path "$out\*" -DestinationPath "$env:USERPROFILE\Desktop\uefn-mcp-dump.zip" -Force
Write-Host "CSV -> $env:USERPROFILE\Desktop\uefn-mcp-catalog.csv"
Write-Host "ZIP -> $env:USERPROFILE\Desktop\uefn-mcp-dump.zip"
