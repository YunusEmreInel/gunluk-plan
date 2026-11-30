# Adds a "Günlük Plan" desktop shortcut for the app.
# Saved as UTF-8 with BOM so Windows PowerShell 5.1 reads the Turkish characters correctly.
$dir = $PSScriptRoot
$venvPythonw = Join-Path $dir ".venv\Scripts\pythonw.exe"
if (Test-Path $venvPythonw) {
    $pythonw = $venvPythonw
} else {
    # Fall back to a real pythonw.exe (skip the Microsoft Store alias in WindowsApps)
    $pythonw = Get-Command pythonw.exe -All -ErrorAction SilentlyContinue |
        Where-Object { $_.Source -notlike "*\WindowsApps\*" } |
        Select-Object -First 1 -ExpandProperty Source
}
if (-not $pythonw) { throw "pythonw.exe not found. Run setup.ps1 first." }
$lnk = Join-Path ([Environment]::GetFolderPath("Desktop")) "Günlük Plan.lnk"
$s = (New-Object -ComObject WScript.Shell).CreateShortcut($lnk)
$s.TargetPath = $pythonw
$s.Arguments = "`"$dir\gunluk_todo.pyw`""
$s.WorkingDirectory = $dir
$s.IconLocation = "$dir\gunluk.ico,0"
$s.Description = "Günlük Plan — Yapılacaklar"
$s.Save()
Write-Host "Shortcut created: $lnk"
