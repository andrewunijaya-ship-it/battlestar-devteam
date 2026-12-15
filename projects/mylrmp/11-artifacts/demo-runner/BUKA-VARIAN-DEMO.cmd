@echo off
chcp 65001 >nul
setlocal EnableExtensions
title BUKA VARIAN DEMO myLRMP

set "RUNNER=C:\Users\Admin\work\lrmp-demo-runner"
if not exist "%RUNNER%\TUKAR-UI.cmd" (
    echo [RALAT] %RUNNER%\TUKAR-UI.cmd tidak dijumpai.
    pause
    exit /b 1
)
cd /d "%RUNNER%"

:menu
cls
echo  BUKA VARIAN DEMO myLRMP
echo  Laman: http://127.0.0.1:8000/pegawai/modul/admin (demo; akaun: admin@doa.gov.my, kata laluan dalam README)
echo.
echo  Pilihan varian (cabang GitHub andrew/admin-ui-*):
echo.
echo   A = 9 item, 4 kumpulan - Rekod (Syarikat/Produk/Laporan) dipindahkan ke modul Pendaftaran Racun
echo   B = 12 item, 5 kumpulan - empat kumpulan kerja + Rekod   [disyorkan]
echo   C = 6 tugas harian + selebihnya dilipat di bawah Lagi (cari)
echo   M = Mega menu + stepper - Semua menu di bar atas, stepper 5 langkah,
echo     lencana Peta Aliran (warna lorong + nombor langkah), P.Pemuka, lencana notifikasi
echo.
echo  T = keluar
echo.
set "PILIH="
set /p PILIH="Pilih (a/b/c/m/t): " 2>nul
if not defined PILIH goto :akhir
if /i "%PILIH%"=="t" goto :akhir
if /i "%PILIH%"=="a" goto :run
if /i "%PILIH%"=="b" goto :run
if /i "%PILIH%"=="c" goto :run
if /i "%PILIH%"=="m" goto :run
echo  [RALAT] Pilihan "%PILIH%" tidak sah - guna a, b, c, m atau t.
goto :menu

:run
echo.
echo  Menukar ke cabang untuk %PILIH% ...
call .\TUKAR-UI.cmd %PILIH% --no-open
if errorlevel 1 (
    echo  [RALAT] Tukar cabang gagal - pastikan repositori bersih (git status).
    goto :menu
)
start "" http://127.0.0.1:8000/pegawai/modul/admin
echo  Varian %PILIH% dibuka. Pilih lagi bila-bila masa.
goto :menu

:akhir
endlocal
exit /b 0
