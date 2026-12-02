@echo off
title Salud y Habitos - Plataforma Inteligente
cd /d "%~dp0"
echo.
echo   Salud ^& Habitos - Plataforma Inteligente
echo.
if not exist ".venv\Scripts\python.exe" (
    echo Creando entorno virtual...
    python -m venv .venv
)
".\.venv\Scripts\python.exe" -m pip install --quiet -r requirements.txt
echo.
echo Abriendo http://localhost:8501
".\.venv\Scripts\python.exe" -m streamlit run app_streamlit.py --server.address 0.0.0.0 --server.port 8501
pause
