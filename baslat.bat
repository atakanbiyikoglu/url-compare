@echo off
setlocal
cd /d "%~dp0"
title SEO URL Eslestirici

echo ---------------------------------------------------
echo SEO Odakli URL Eslestirici Baslatiliyor...
echo ---------------------------------------------------

REM 1. Python Kontrolu
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [HATA] Python bulunamadi! 
    echo Lutfen bilgisayariniza Python yukleyin ve kurulumda "Add Python to PATH" secenegini isaretleyin.
    echo https://www.python.org/downloads/
    pause
    exit /b
)

REM 2. Sanal Ortam (venv) Kontrolu ve Kurulumu
if not exist ".venv" (
    echo [BILGI] Ilk kurulum yapiliyor, lutfen bekleyin...
    python -m venv .venv
    
    if not exist ".venv\Scripts\activate.bat" (
        echo [HATA] Sanal ortam olusturulamadi.
        pause
        exit /b
    )
    
    echo [BILGI] Kutuphaneler yukleniyor...
    call .venv\Scripts\activate.bat
    
    REM pip guncelle ve gereksinimleri yukle
    python -m pip install --upgrade pip >nul 2>&1
    pip install -r python-processor\requirements.txt
    
    if %errorlevel% neq 0 (
        echo [HATA] Kutuphaneler yuklenirken hata olustu. Internet baglantinizi kontrol edin.
        pause
        exit /b
    )
    
    cls
    echo ---------------------------------------------------
    echo Kurulum Tamamlandi!
    echo ---------------------------------------------------
) else (
    call .venv\Scripts\activate.bat
)

REM 3. Dosya Kontrolu
if not exist "python-processor\server.py" (
    echo [HATA] server.py dosyasi bulunamadi! Dosyalarin tam oldugundan emin olun.
    pause
    exit /b
)

echo.
echo Sunucu baslatiliyor...
echo Tarayiciniz otomatik acilacak.
echo Calismayi durdurmak icin bu pencereyi kapatabilirsiniz.
echo ---------------------------------------------------
echo.

REM Tarayiciyi ac
start "" "index.html"

REM Sunucuyu baslat
python python-processor\server.py

pause