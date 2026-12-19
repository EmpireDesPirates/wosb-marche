@echo off
chcp 65001 >nul 2>&1
title WoSB Market Client - Setup

echo ============================================
echo   WoSB Market Client - Setup complet
echo ============================================
echo.

:: --- Verifier Python ---
python --version >nul 2>&1
if errorlevel 1 (
    echo [!ERREUR!] Python n'est pas installe.
    echo Telecharge Python sur https://python.org
    pause
    exit /b 1
)
echo [OK] Python detecte.

:: --- Installer deps Python ---
echo [..] Installation des dependances Python...
pip install requests pytesseract Pillow mss --quiet
echo [OK] Depances Python installees.

:: --- Verifier Tesseract OCR ---
set TESSERACT_FOUND=
for %%D in (
    "C:\Program Files\Tesseract-OCR"
    "C:\Program Files (x86)\Tesseract-OCR"
) do (
    if exist "%%~D\tesseract.exe" (
        set TESSERACT_FOUND=%%~D
        goto :tesseract_path
    )
)
:tesseract_path

if not defined TESSERACT_FOUND (
    echo [..] Binaire Tesseract introuvable.
    echo.
    echo Telecharge l'installeur ici :
    echo https://github.com/UB-Mannheim/tesseract/wiki
    echo.
    echo Cherche "tesseract-ocr-w64-setup-*.exe"
    echo et installe-le, puis relance ce script.
    echo.
    pause
    exit /b 0
)

:: --- Ajouter au PATH ---
echo [..] Tesseract trouve dans: %TESSERACT_FOUND%
setx PATH "%PATH%;%TESSERACT_FOUND%" >nul 2>&1
set PATH=%PATH%;%TESSERACT_FOUND%
set TESSERACT_OK=1

:: --- Verif que pytesseract le voit ---
for /f "tokens=*" %%i in ('tesseract --version 2^>^&1') do set TESS_VER=%%i
echo [OK] %TESS_VER%

:: --- Config .env (token GitHub) ---
echo [..] Configuration .env...
if exist "%~dp0.env" (
    echo [OK] .env deja present.
) else (
    copy "%~dp0.env.example" "%~dp0.env" >nul 2>&1
    echo [OK] .env cree depuis .env.example
)

:: --- Verif token ---
set HAS_TOKEN=
if defined GITHUB_TOKEN set HAS_TOKEN=1
findstr /c:"GITHUB_TOKEN=" "%~dp0.env" >nul 2>&1
if not errorlevel 1 (
    for /f "tokens=1,* delims==" %%a in ('findstr /c:"GITHUB_TOKEN=" "%~dp0.env"') do (
        if not "%%b"=="" if not "%%b"=="ghp_xxx_mettre_ici" set HAS_TOKEN=1
    )
)
if defined HAS_TOKEN (
    echo [OK] GITHUB_TOKEN configure.
) else (
    echo [!] GITHUB_TOKEN non configure.
    echo     Edite le fichier .env et mets GITHUB_TOKEN=ghp_TON_TOKEN
    echo     ^(https://github.com/settings/tokens, scope 'repo'^)
)

:: --- Test final ---
echo [..] Test du client...
python "%~dp0client.py" --mode auto --server eu1
echo.
echo ============================================
echo   Setup termine !
echo ============================================
pause
