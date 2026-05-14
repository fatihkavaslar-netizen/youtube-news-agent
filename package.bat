@echo off
TITLE YouTube Haber Ajani - Dagitim Paketi Olustur
chcp 65001 >nul 2>&1
cd /d "%~dp0"

echo ============================================
echo   YouTube Haber Ajani - Dagitim Paketi
echo ============================================
echo.
echo Bu script venv, log, db ve gecici dosyalar
echo haric temiz bir dagitim klasoru olusturur.
echo.

:: Hedef klasor
set "DIST_NAME=youtubeNewsAgent"
set "DIST_DIR=%~dp0..\%DIST_NAME%_DIST"

if exist "%DIST_DIR%" (
    echo Eski dagitim klasoru siliniyor...
    rmdir /s /q "%DIST_DIR%"
)

mkdir "%DIST_DIR%"
mkdir "%DIST_DIR%\src"

echo Dosyalar kopyalaniyor...
echo.

:: Ana dosyalar
copy "install.bat"            "%DIST_DIR%\" >nul && echo   [OK] install.bat
copy "run_daily.bat"          "%DIST_DIR%\" >nul && echo   [OK] run_daily.bat
copy "package.bat"            "%DIST_DIR%\" >nul && echo   [OK] package.bat
copy "setup_scheduler.bat"    "%DIST_DIR%\" >nul 2>&1 && echo   [OK] setup_scheduler.bat
copy "requirements.txt"       "%DIST_DIR%\" >nul && echo   [OK] requirements.txt
copy "config.example.yaml"    "%DIST_DIR%\" >nul && echo   [OK] config.example.yaml
copy "README.md"              "%DIST_DIR%\" >nul 2>&1 && echo   [OK] README.md
copy "DEVELOPER_GUIDE.md"     "%DIST_DIR%\" >nul 2>&1 && echo   [OK] DEVELOPER_GUIDE.md

if exist ".gitignore" (
    copy ".gitignore" "%DIST_DIR%\" >nul && echo   [OK] .gitignore
)

:: src/ klasoru
copy "src\*.py" "%DIST_DIR%\src\" >nul && echo   [OK] src\*.py
copy "main.py"  "%DIST_DIR%\" >nul && echo   [OK] main.py

echo.
echo ============================================
echo   PAKET OLUSTURULDU!
echo ============================================
echo.
echo   Konum : %DIST_DIR%
echo.
echo   Hedef PC kurulum adimlari:
echo     1. install.bat          (bir kere - venv kurar)
echo     2. config.yaml duzenle  (API anahtarlarini gir)
echo     3. run_daily.bat        (manuel test)
echo     4. setup_scheduler.bat  (otomatik gunluk calistirma)
echo.
pause