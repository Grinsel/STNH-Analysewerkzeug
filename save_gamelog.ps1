# save_gamelog.ps1
# Sichert die Stellaris game.log automatisch beim Beenden des Spiels

# Pfad automatisch anhand des aktuellen Benutzers ermitteln
$stellarisLogDir = "$env:USERPROFILE\Documents\Paradox Interactive\Stellaris\logs"
$gamelog         = "$stellarisLogDir\game.log"
$backupDir       = "$stellarisLogDir\backup"
$processName     = "stellaris"

# Backup-Ordner erstellen falls nicht vorhanden
New-Item -ItemType Directory -Force -Path $backupDir | Out-Null

Write-Host "=== Stellaris GameLog Backup ===" -ForegroundColor Cyan
Write-Host "Log-Quelle : $gamelog"
Write-Host "Backup-Ziel: $backupDir"
Write-Host ""

while ($true) {
    Write-Host "Warte darauf, dass Stellaris startet..." -ForegroundColor Yellow

    # Warten bis Stellaris läuft
    while (-not (Get-Process -Name $processName -ErrorAction SilentlyContinue)) {
        Start-Sleep -Seconds 5
    }

    Write-Host "Stellaris läuft. Warte auf Beendigung..." -ForegroundColor Green

    # Warten bis Stellaris beendet wird
    Wait-Process -Name $processName -ErrorAction SilentlyContinue

    # Kurz warten damit die Datei vollständig geschrieben wird
    Start-Sleep -Seconds 3

    # Zeitstempel und Backup
    $timestamp   = Get-Date -Format "yyyy-MM-dd_HH-mm-ss"
    $destination = "$backupDir\game_$timestamp.log"

    if (Test-Path $gamelog) {
        Copy-Item -Path $gamelog -Destination $destination
        Write-Host "Gesichert: game_$timestamp.log" -ForegroundColor Cyan
    } else {
        Write-Host "WARNUNG: game.log nicht gefunden unter: $gamelog" -ForegroundColor Red
    }
}
