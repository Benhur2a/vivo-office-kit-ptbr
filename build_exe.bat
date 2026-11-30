@echo off
REM =====================================================================
REM  vivo Office Kit - Traducao PT-BR
REM  Compila gui_patcher.py em dist\vivo-office-kit-ptbr.exe (PyInstaller)
REM =====================================================================
setlocal
chcp 65001 >nul

cd /d "%~dp0"

echo === vivo Office Kit PT-BR - build_exe ===
echo.

REM --- 1. Verifica / instala pyinstaller ---------------------------------
echo [1/3] Verificando pyinstaller...
python -m PyInstaller --version >nul 2>&1
if errorlevel 1 (
    echo pyinstaller nao encontrado. Instalando via pip...
    python -m pip install --upgrade pyinstaller
    if errorlevel 1 (
        echo [ERRO] Falha ao instalar pyinstaller.
        exit /b 1
    )
) else (
    echo pyinstaller encontrado.
)
echo.

REM --- 2. Compila o executavel standalone --------------------------------
echo [2/3] Compilando dist\vivo-office-kit-translator.exe...
python -m PyInstaller ^
    --noconfirm ^
    --clean ^
    --onefile ^
    --noconsole ^
    --uac-admin ^
    --name vivo-office-kit-translator ^
    --add-data "translations_extra_ptbr.json;." ^
    --add-data "ui_dom_dict_ptbr.json;." ^
    --add-data "ptbr_dom_translator_template.js;." ^
    --add-data "translations_extra_en.json;." ^
    --add-data "ui_dom_dict_en.json;." ^
    --add-data "en_dom_translator_template.js;." ^
    gui_patcher.py

if errorlevel 1 (
    echo [ERRO] Falha na compilacao com pyinstaller.
    exit /b 1
)
echo.

REM --- 3. Concluido ------------------------------------------------------
echo [3/3] Build concluido!
echo Executavel gerado em: %~dp0dist\vivo-office-kit-translator.exe
echo.
endlocal
