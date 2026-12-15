@echo off
chcp 65001 >nul
setlocal
rem Switch the local demo between the three ADMIN menu variants (A, B, C) and open the module page.
set "REPO=C:\Users\Admin\work\mylrmp2"

rem ---- find git: PATH, Git for Windows, the Hermes portable tools folder ----------
set "GIT="
for %%P in (git.exe) do if not defined GIT if not "%%~$PATH:P"=="" set "GIT=%%~$PATH:P"
if not defined GIT if exist "%ProgramFiles%\Git\cmd\git.exe" set "GIT=%ProgramFiles%\Git\cmd\git.exe"
if not defined GIT if exist "%ProgramFiles%\Git\bin\git.exe" set "GIT=%ProgramFiles%\Git\bin\git.exe"
if not defined GIT if exist "%LOCALAPPDATA%\Programs\Git\cmd\git.exe" set "GIT=%LOCALAPPDATA%\Programs\Git\cmd\git.exe"
if not defined GIT for /d %%D in ("%LOCALAPPDATA%\hermes\tools\git-*") do if exist "%%~D\ucrt64\bin\git.exe" set "GIT=%%~D\ucrt64\bin\git.exe"
if not defined GIT for /d %%D in ("%LOCALAPPDATA%\hermes\tools\git-*") do if exist "%%~D\cmd\git.exe" set "GIT=%%~D\cmd\git.exe"
if not defined GIT for /d %%D in ("%LOCALAPPDATA%\hermes\tools\git-*") do if exist "%%~D\bin\git.exe" set "GIT=%%~D\bin\git.exe"
if not defined GIT (
  echo   [RALAT] git tidak dijumpai. Pasang Git for Windows, kemudian jalankan fail ini semula.
  echo   [ERROR] git not found. Install Git for Windows, then run this file again.
  pause
  exit /b 1
)
echo   Git: %GIT%

set "PILIH=%~1"
if "%PILIH%"=="" set /p "PILIH=Pilih varian (a / b / c / m): "
if /i "%PILIH%"=="a" set "CABANG=andrew/admin-ui-a"
if /i "%PILIH%"=="b" set "CABANG=andrew/admin-ui-b"
if /i "%PILIH%"=="c" set "CABANG=andrew/admin-ui-c"
if /i "%PILIH%"=="m" set "CABANG=andrew/admin-ui-mega"
if /i "%PILIH%"=="mega" set "CABANG=andrew/admin-ui-mega"
if "%CABANG%"=="" (
  echo Pilihan tidak sah. Guna a, b, c atau m.
  pause
  exit /b 1
)
"%GIT%" -C "%REPO%" checkout -q "%CABANG%"
if errorlevel 1 (
  echo Gagal menukar cabang. Pastikan repositori bersih ^(lihat "%GIT%" -C "%REPO%" status^).
  echo Failed to switch branch. Make sure the working copy is clean.
  pause
  exit /b 1
)
echo Sekarang: %CABANG%
if /i "%~2"=="--no-open" (
  echo Paparan dilangkau ^(--no-open^).
  exit /b 0
)
echo Membuka http://127.0.0.1:8000/pegawai/modul/admin ...
start "" "http://127.0.0.1:8000/pegawai/modul/admin"
pause
