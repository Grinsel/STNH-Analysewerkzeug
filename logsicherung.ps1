# logsicherung.ps1
# Erweiterte Fassung von save_gamelog.ps1: sichert nach jedem Spielende game.log UND error.log
# (beide werden bei jedem Stellaris-Start geleert). Behaelt die letzten 30 Sicherungen je Datei.
# Start unsichtbar:  powershell -WindowStyle Hidden -ExecutionPolicy Bypass -File "<Pfad>\logsicherung.ps1"

$logDir      = "$env:USERPROFILE\Documents\Paradox Interactive\Stellaris\logs"
$backupDir   = "$logDir\backup"
$processName = "stellaris"
$keep        = 30

New-Item -ItemType Directory -Force -Path $backupDir | Out-Null

while ($true) {
    # Warten bis Stellaris laeuft
    while (-not (Get-Process -Name $processName -ErrorAction SilentlyContinue)) {
        Start-Sleep -Seconds 5
    }
    # Warten bis Stellaris beendet ist
    Wait-Process -Name $processName -ErrorAction SilentlyContinue
    Start-Sleep -Seconds 3

    $stamp = Get-Date -Format "yyyy-MM-dd_HH-mm-ss"
    foreach ($name in @("game", "error")) {
        $src = "$logDir\$name.log"
        if (Test-Path $src) {
            Copy-Item -Path $src -Destination "$backupDir\${name}_$stamp.log"
        }
        # Alte Sicherungen aufraeumen
        Get-ChildItem "$backupDir\${name}_*.log" | Sort-Object Name -Descending |
            Select-Object -Skip $keep | Remove-Item -ErrorAction SilentlyContinue
    }
}
