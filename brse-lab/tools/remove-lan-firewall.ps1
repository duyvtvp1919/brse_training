# Remove only the firewall rule added for this demo.
$ErrorActionPreference = 'Stop'
$labRoot = Split-Path -Parent $PSScriptRoot
$resultPath = Join-Path $labRoot 'data\firewall-status.json'
$ruleName = 'BrSE-Lab-LAN-8765'
try {
    if (Get-NetFirewallRule -Name $ruleName -ErrorAction SilentlyContinue) {
        Remove-NetFirewallRule -Name $ruleName -ErrorAction Stop
    }
    if (Get-NetFirewallRule -Name $ruleName -ErrorAction SilentlyContinue) {
        throw 'The BrSE Lab firewall rule still exists.'
    }
    @{success = $true; rule = $ruleName; removed = $true} | ConvertTo-Json | Set-Content -LiteralPath $resultPath -Encoding UTF8
} catch {
    @{success = $false; error = $_.Exception.Message} | ConvertTo-Json | Set-Content -LiteralPath $resultPath -Encoding UTF8
    exit 1
}
