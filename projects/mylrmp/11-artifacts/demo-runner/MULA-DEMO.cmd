@echo off
setlocal enabledelayedexpansion
cd /d "%~dp0"
title MyLRMP demo aliran

rem ---- cari Node.js (PATH, Hermes tools, Program Files) -------------------
set "NODE="
for %%P in (node.exe) do if not defined NODE if not "%%~$PATH:P"=="" set "NODE=%%~$PATH:P"
if not defined NODE if exist "%ProgramFiles%\nodejs\node.exe" set "NODE=%ProgramFiles%\nodejs\node.exe"
if not defined NODE if exist "%LOCALAPPDATA%\Programs\nodejs\node.exe" set "NODE=%LOCALAPPDATA%\Programs\nodejs\node.exe"
if not defined NODE for /d %%D in ("%LOCALAPPDATA%\hermes\tools\node-*") do if exist "%%D\node.exe" set "NODE=%%D\node.exe"
if not defined NODE (
  echo.
  echo   [RALAT] Node.js tidak dijumpai. / Node.js not found.
  echo   Pasang Node LTS dari https://nodejs.org, kemudian jalankan fail ini semula.
  echo   Install Node LTS from https://nodejs.org, then run this file again.
  echo.
  pause
  exit /b 1
)
echo   Node: %NODE%

rem ---- pastikan tapak demo hidup ------------------------------------------
echo.
echo   MyLRMP demo - tapak demo mesti hidup di http://127.0.0.1:8000
curl -s -o nul http://127.0.0.1:8000/industri/login
if errorlevel 1 (
  echo.
  echo   [RALAT] Tapak demo tidak menjawab. Hidupkan dulu:
  echo      cd C:\Users\Admin\work\mylrmp2
  echo      php artisan serve
  echo      npm run dev
  echo.
  pause
  exit /b 1
)
echo   Tapak demo OK. Tetingkap Chrome akan dibuka dan skrip mula menekan.
echo   Tutup tetingkap Chrome bila demo tamat.
echo.
set "NODE_OPTIONS="
"%NODE%" demo-aliran.mjs --dwell=5000 %*
echo.
pause
