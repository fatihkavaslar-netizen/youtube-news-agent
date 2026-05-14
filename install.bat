@echo off
TITLE YouTube Haber Ajani - Kurulum / Installation
chcp 65001 >nul 2>&1
cd /d "%~dp0"

echo ============================================
echo   YouTube Haber Ajani - Otomatik Kurulum
echo ============================================
echo.
echo Calisma dizini: %CD%
echo.

:: ---- 1. Python Kontrolu ----
echo [1/4] Python kontrol ediliyor...

where python >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo HATA: Python bulunamadi!
    echo.
    echo Python'u su adresten indirin:
    echo   https://www.python.org/downloads/
    echo.
    echo Kurulum sirasinda "Add Python to PATH" secenegini isaretleyin!
    echo.
    pause
    exit /b 1
)

for /f "tokens=*" %%i in ('python --version 2^>^&1') do set PYTHON_VER=%%i
echo   Bulunan: %PYTHON_VER%

python -c "import sys; exit(0 if sys.version_info >= (3, 10) else 1)" >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo HATA: Python 3.10 veya uzeri gerekli!
    echo Mevcut: %PYTHON_VER%
    echo.
    pause
    exit /b 1
)
echo   [OK]
echo.

:: ---- 2. Eski venv Temizligi ----
echo [2/4] Sanal ortam hazirlaniyor...

if exist "venv" (
    echo   Eski venv siliniyor...
    rmdir /s /q "venv"
    if exist "venv" (
        echo   UYARI: venv tam silinemedi. Lutfen manuel olarak silin.
        pause
        exit /b 1
    )
)

python -m venv venv

if not exist "venv\Scripts\activate.bat" (
    echo.
    echo HATA: Sanal ortam olusturulamadi!
    echo   python -m venv venv komutu basarisiz oldu.
    echo.
    pause
    exit /b 1
)
echo   [OK]
echo.

:: ---- 3. Paketleri Yukle ----
echo [3/4] Python paketleri yukleniyor...
echo   (Bu islem internet baglantisi gerektirir, birkac dakika surebilir)
echo.

call venv\Scripts\activate.bat

pip install --upgrade pip wheel setuptools >nul 2>&1

:: pip-system-certs: kurumsal proxy/firewall ortamlarinda SSL hatalarini onler.
:: Windows sertifika deposunu requests/urllib3 icin kullanilabilir hale getirir.
echo   SSL sertifika destegi yukleniyor (pip-system-certs)...
pip install --trusted-host pypi.org --trusted-host files.pythonhosted.org pip-system-certs >nul 2>&1

pip install -r requirements.txt

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo HATA: Paket yukleme basarisiz oldu!
    echo   Internet baglantinizi kontrol edin.
    echo.
    pause
    exit /b 1
)
echo.
echo   [OK]
echo.

:: ---- 4. Yapilandirma ----
echo [4/4] Yapilandirma dosyalari kontrol ediliyor...

if not exist "config.yaml" (
    if exist "config.example.yaml" (
        copy "config.example.yaml" "config.yaml" >nul
        echo   config.yaml olusturuldu (ornekten kopyalandi)
        echo   !! LUTFEN config.yaml dosyasini duzenleyip API anahtarlarinizi girin !!
    ) else (
        echo   UYARI: config.example.yaml bulunamadi!
    )
) else (
    echo   config.yaml [OK]
)

echo.
echo ============================================
echo   KURULUM TAMAMLANDI!
echo ============================================
echo.
echo   Sonraki adimlar:
echo     1. config.yaml dosyasini bir metin editoru ile acin
echo     2. Gemini ve Telegram API anahtarlarinizi girin
echo     3. Takip etmek istediginiz YouTube kanallarini ekleyin
echo     4. run_daily.bat ile test edin
echo     5. setup_scheduler.bat ile otomatik gunluk calistirma kurun
echo.
pause