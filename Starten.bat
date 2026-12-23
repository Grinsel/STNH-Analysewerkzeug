@echo off
rem Startet den STNH-Lokalisierungsscanner. Sucht zuerst den Python-Launcher "py", dann "python".
cd /d "%~dp0"
where py >nul 2>nul && (start "" pyw -3 "STNH Loc Scanner.pyw" & exit /b)
where pythonw >nul 2>nul && (start "" pythonw "STNH Loc Scanner.pyw" & exit /b)
where python >nul 2>nul && (python gui.py & exit /b)
echo Python wurde nicht gefunden. Bitte "Starten.bat" in PyCharm oeffnen oder gui.py dort ausfuehren.
pause
