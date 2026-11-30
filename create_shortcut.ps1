# Adds a "Günlük" desktop shortcut for the app.
$dir = $PSScriptRoot
$pythonw = (Get-Command pythonw.exe -ErrorAction Stop).Source
$lnk = Join-Path ([Environment]::GetFolderPath("Desktop")) "Günlük.lnk"
$s = (New-Object -ComObject WScript.Shell).CreateShortcut($lnk)
$s.TargetPath = $pythonw
$s.Arguments = "`"$dir\gunluk_todo.pyw`""
$s.WorkingDirectory = $dir
$s.IconLocation = "$dir\gunluk.ico"
$s.Description = "Günlük — Yapılacaklar"
$s.Save()
Write-Host "Shortcut created: $lnk"
