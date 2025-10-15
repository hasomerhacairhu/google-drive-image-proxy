$envContent = Get-Content -Raw ".\.env"
$envContent -split '\r?\n' | ForEach-Object {
    $pair = $_.Trim()
    if ($pair -and -not $pair.StartsWith('#')) {
        $kv = $pair.Split('=',2)
        if ($kv.Length -eq 2) {
            [System.Environment]::SetEnvironmentVariable($kv[0], $kv[1], 'Process')
        }
    }
}
$port = $env:PORT -or '80'
$p = Start-Process -FilePath '.venv\Scripts\python.exe' -ArgumentList '-m','uvicorn','src.app.main:app','--host','127.0.0.1','--port',$port -PassThru
$p.Id | Out-File .\server.pid -Encoding ascii
Write-Host 'Started' $p.Id
