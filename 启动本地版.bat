@echo off
rem Double-click to start the local preview server (port 4173, LAN reachable) and open the game.
setlocal
cd /d "%~dp0"
curl -s -o nul --max-time 2 http://127.0.0.1:4173/ >nul 2>nul
if not errorlevel 1 goto open
start "Local preview (close this window to stop)" /min cmd /c node node_modules\vite\bin\vite.js preview --host 0.0.0.0 --port 4173 --strictPort
set n=0
:wait
curl -s -o nul --max-time 1 http://127.0.0.1:4173/ >nul 2>nul
if not errorlevel 1 goto open
set /a n+=1
if %n% lss 20 (
  ping -n 2 127.0.0.1 >nul
  goto wait
)
echo Preview server did not start. Please run "npm install" in this folder first.
pause
exit /b 1
:open
start "" "http://127.0.0.1:4173/"
exit /b 0
