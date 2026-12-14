@echo off
chcp 65001 >nul
setlocal
rem Switch the local demo between the three ADMIN menu variants (A, B, C) and open the module page.
set "REPO=C:\Users\Admin\work\mylrmp2"
set "PILIH=%~1"
if "%PILIH%"=="" set /p "PILIH=Pilih varian (a / b / c): "
if /i "%PILIH%"=="a" set "CABANG=andrew/admin-ui-a"
if /i "%PILIH%"=="b" set "CABANG=andrew/admin-ui-b"
if /i "%PILIH%"=="c" set "CABANG=andrew/admin-ui-c"
if "%CABANG%"=="" (
  echo Pilihan tidak sah. Guna a, b atau c.
  pause
  exit /b 1
)
git -C "%REPO%" checkout -q "%CABANG%"
if errorlevel 1 (
  echo Gagal menukar cabang. Pastikan repositori bersih.
  pause
  exit /b 1
)
echo Sekarang: %CABANG%
echo Membuka http://127.0.0.1:8000/pegawai/modul/admin ...
start "" "http://127.0.0.1:8000/pegawai/modul/admin"
pause
