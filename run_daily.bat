@echo off
chcp 65001 >nul
cd /d "%~dp0"

:: venv var mi?
if not exist "venv\Scripts\activate.bat" (
    echo HATA: venv bulunamadi. Once install.bat calistirin.
    pause
    exit /b 1
)

:: venv gecerli mi? (baska makineden kopyalandiysa bozuk olabilir)
set VENV_OK=0
if exist "venv\Scripts\python.exe" (
    if exist "venv\pyvenv.cfg" (
        for /f "tokens=3" %%i in ('findstr /b "home" "venv\pyvenv.cfg"') do (
            if exist "%%i\python.exe" set VENV_OK=1
        )
    )
)

if "%VENV_OK%"=="0" (
    echo venv bozuk veya baska makineden kopyalanmis, yeniden olusturuluyor...
    rmdir /s /q venv 2>nul
    python -m venv venv
    if errorlevel 1 (
        echo HATA: venv olusturulamadi.
        pause
        exit /b 1
    )
    call venv\Scripts\activate.bat
    pip install -r requirements.txt
)

:: config.yaml var mi?
if not exist "config.yaml" (
    echo HATA: config.yaml bulunamadi. Once install.bat calistirin.
    pause
    exit /b 1
)

call venv\Scripts\activate.bat

:: CLI argumanlarini forward et (--check, --version, --help vb.) ve
:: Python'in cikis kodunu kabugun cikis kodu olarak yansit (mirrors run.sh).
python "%~dp0main.py" %*
exit /b %ERRORLEVEL%