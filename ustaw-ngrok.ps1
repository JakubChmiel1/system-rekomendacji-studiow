$ErrorActionPreference = 'Stop'
$taskSecretPath = Join-Path $PSScriptRoot '.secrets'
$taskConfigPath = Join-Path $taskSecretPath 'ngrok.yml'
$taskTokenPointer = [IntPtr]::Zero

try {
    Write-Host 'Skopiuj sam token z https://dashboard.ngrok.com/get-started/your-authtoken'
    $taskSecureToken = Read-Host 'Wklej token ngrok (wpis bedzie ukryty)' -AsSecureString
    $taskTokenPointer = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($taskSecureToken)
    $taskToken = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($taskTokenPointer).Trim()
    if ($taskToken -notmatch '^[A-Za-z0-9_-]{20,256}$') {
        throw 'Wklej sam token, bez polecenia ngrok config add-authtoken.'
    }

    $null = New-Item -ItemType Directory -Path $taskSecretPath -Force
    $taskTokenYaml = ConvertTo-Json -InputObject $taskToken -Compress
    $taskConfig = "version: 3`nagent:`n  authtoken: $taskTokenYaml`n  web_addr: false`n  inspect_db_size: -1`n  update_check: false`n  log: stdout`n  log_format: json`n"
    [IO.File]::WriteAllText($taskConfigPath, $taskConfig, [Text.UTF8Encoding]::new($false))
    Write-Host 'Zapisano lokalna konfiguracje ngrok. Token nie zostal wyswietlony.'
    Write-Host 'Uruchom: docker compose -f compose.yaml -f compose.ngrok.yaml up --build -d --wait'
} finally {
    if ($taskTokenPointer -ne [IntPtr]::Zero) {
        [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($taskTokenPointer)
    }
    if ($null -ne $taskSecureToken) { $taskSecureToken.Dispose() }
    $taskToken = $null
    $taskTokenYaml = $null
    $taskConfig = $null
}
