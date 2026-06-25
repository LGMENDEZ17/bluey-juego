@echo off
echo ====================================
echo  Bluey - La Aventura
echo  Cargando juego...
echo ====================================

cd /d "%~dp0"

"C:\Users\soles\AppData\Local\Programs\Python\Python312\python.exe" bluey_juego.py

if errorlevel 1 (
    echo.
    echo Instalando dependencias...
    "C:\Users\soles\AppData\Local\Programs\Python\Python312\python.exe" -m pip install pygame --quiet
    "C:\Users\soles\AppData\Local\Programs\Python\Python312\python.exe" bluey_juego.py
)

pause
