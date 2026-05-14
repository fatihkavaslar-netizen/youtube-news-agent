@echo off
TITLE YouTube Haber Ajani - Zamanlanmis Gorev Kurulumu
chcp 65001 >nul 2>&1
cd /d "%~dp0"

echo ============================================
echo   YouTube Haber Ajani
echo   Windows Zamanlanmis Gorev Kurulumu
echo ============================================
echo.
echo Bu script, ajan her gun otomatik olarak
echo calisacak sekilde ayarlar.
echo.
echo   Gorev Adi : YouTubeHaberAjani
echo   Varsayilan: Her gun saat 07:00
echo.

:: Admin yetkisi gerekiyor mu kontrol et
net session >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo UYARI: Bu script yonetici (Admin) olarak calistirilmali.
    echo Lutfen sag tiklayip "Yonetici olarak calistir" secin.
    echo.
    pause
    exit /b 1
)

:: venv kurulu mu?
if not exist "%~dp0venv\Scripts\python.exe" (
    echo HATA: venv bulunamadi. Once install.bat calistirin.
    pause
    exit /b 1
)

:: config.yaml var mi?
if not exist "%~dp0config.yaml" (
    echo HATA: config.yaml bulunamadi. Once install.bat calistirin ve yapilandirin.
    pause
    exit /b 1
)

:: Saat sorgusu
set /p RUN_HOUR=Kacta calissin? (sadece saati yazin, ornek: 7 veya 22, varsayilan: 7): 
if "%RUN_HOUR%"=="" set RUN_HOUR=7

:: Sayi dogrulamasi
echo %RUN_HOUR%| findstr /r "^[0-9][0-9]*$" >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo HATA: Gecersiz saat degeri. Sadece sayi girin (0-23).
    pause
    exit /b 1
)
if %RUN_HOUR% GTR 23 (
    echo HATA: Saat 0-23 arasinda olmali.
    pause
    exit /b 1
)

:: Saati 2 haneli formatla
set "RUN_TIME=0%RUN_HOUR%:00"
if %RUN_HOUR% GEQ 10 set "RUN_TIME=%RUN_HOUR%:00"

:: Mevcut kullanicinin tam adini al
set "RUN_USER=%USERDOMAIN%\%USERNAME%"

echo.
echo Zamanlanmis gorev olusturuluyor: Her gun %RUN_TIME% (%RUN_USER%)...

:: Eski gorevi sil (varsa)
schtasks /delete /tn "YouTubeHaberAjani" /f >nul 2>&1

:: Yeni gorev olustur (mevcut kullanici ile)
schtasks /create ^
    /tn "YouTubeHaberAjani" ^
    /tr "\"%~dp0run_daily.bat\"" ^
    /sc DAILY ^
    /st %RUN_TIME% ^
    /ru %RUN_USER% ^
    /rl HIGHEST ^
    /f

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo HATA: Zamanlanmis gorev olusturulamadi.
    echo Yonetici yetkisiyle tekrar deneyin.
    echo.
    pause
    exit /b 1
)

echo.
echo   [OK] Zamanlanmis gorev olusturuldu.
echo.

:: Dogrulama
echo Gorev bilgileri:
schtasks /query /tn "YouTubeHaberAjani" /fo LIST 2>nul | findstr /i "Gorev Ad\|Task Name\|Sonraki\|Next Run\|Durum\|Status"

echo.
echo ============================================
echo   KURULUM TAMAMLANDI!
echo ============================================
echo.
echo   Her gun saat %RUN_TIME%'de otomatik calisacak.
echo.
echo   Iptal etmek icin:
echo     schtasks /delete /tn "YouTubeHaberAjani" /f
echo.
echo   Manuel test icin:
echo     schtasks /run /tn "YouTubeHaberAjani"
echo.
pause