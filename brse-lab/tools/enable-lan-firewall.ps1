# Run as Administrator. Allows only the demo port from the local subnet.
$ErrorActionPreference = 'Stop'
$labRoot = Split-Path -Parent $PSScriptRoot
$resultPath = Join-Path $labRoot 'data\firewall-status.json'
$ruleName = 'BrSE-Lab-LAN-8765'
try {
    $rule = Get-NetFirewallRule -Name $ruleName -ErrorAction SilentlyContinue
    if (-not $rule) {
        New-NetFirewallRule -Name $ruleName -DisplayName 'BrSE Lab LAN 8765' -Direction Inbound -Action Allow -Protocol TCP -LocalPort 8765 -LocalAddress 192.168.1.31,192.168.1.46 -RemoteAddress LocalSubnet -Profile Any | Out-Null
    } else {
        Set-NetFirewallRule -Name $ruleName -Enabled True -Direction Inbound -Action Allow -Protocol TCP -LocalPort 8765 -LocalAddress 192.168.1.31,192.168.1.46 -RemoteAddress LocalSubnet -Profile Any | Out-Null
    }
    $rule = Get-NetFirewallRule -Name $ruleName
    @{success = $true; rule = $rule.Name; enabled = [string]$rule.Enabled} | ConvertTo-Json | Set-Content -LiteralPath $resultPath -Encoding UTF8
} catch {
    @{success = $false; error = $_.Exception.Message} | ConvertTo-Json | Set-Content -LiteralPath $resultPath -Encoding UTF8
    exit 1
}
