@echo off
rem Startet den STNH-Lokalisierungsscanner. Sucht zuerst den Python-Launcher "py", dann "python". Windows bringt ein "python" mit, das nur den Store oeffnet:
rem Darum zaehlt nur, was wirklich etwas ausfuehrt.
cd /d "%~dp0"
py -3 -c "" >nul 2>nul && (start "" pyw -3 "STNH Loc Scanner.pyw" & exit /b)
where pythonw >nul 2>nul && (start "" pythonw "STNH Loc Scanner.pyw" & exit /b)
python -c "" >nul 2>nul && (python gui.py & exit /b)
if exist ARGUS.bat (call ARGUS.bat & exit /b)
echo.
echo   Es fehlt noch Python. Das ist kostenlos und schnell installiert.
echo.
echo   1. Eine Taste druecken: Die Seite www.python.org/downloads geht auf.
echo   2. Dort Python fuer Windows herunterladen, 3.12 oder neuer, und die Datei oeffnen.
echo      Fragt sie nach "Add python.exe to PATH", bitte ankreuzen.
echo   3. Danach "Starten.bat" noch einmal doppelt anklicken.
echo.
pause
start "" https://www.python.org/downloads/
