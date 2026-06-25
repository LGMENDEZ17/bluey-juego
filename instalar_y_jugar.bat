@echo off
chcp 65001 >nul
title Bluey - La Aventura

echo ============================================
echo        🐾  BLUEY - LA AVENTURA  🐾
echo ============================================
echo.
echo Buscando Python...

where python >nul 2>&1
if %errorlevel% neq 0 (
    echo ¡Python no encontrado!
    echo Descargalo de: https://www.python.org/downloads/
    echo IMPORTANTE: Marca "Add Python to PATH" al instalar
    pause
    exit /b
)

echo Python encontrado: 
python --version
echo.
echo Instalando dependencias...
python -m pip install --upgrade pip --quiet
python -m pip install pygame numpy --quiet
echo.
echo ============================================
echo        ¡A JUGAR!
echo ============================================
echo.
echo Controles:
echo   [1] Keepy Uppy  - Toca los globos
echo   [2] Xilofono    - Memoria musical
echo   [3] La Garra    - Atrapa premios
echo   [ESC] Salir
echo.
echo Iniciando juego...
echo.

python "%~dp0bluey_juego.py"

if %errorlevel% neq 0 (
    echo.
    echo Hubo un error al ejecutar el juego.
    pause
)
