@echo off
cd /d "%~dp0"
python main.py || py main.py
if errorlevel 1 (
    echo.
    echo Khong chay duoc. Hay kiem tra may da cai Python 3 chua: https://www.python.org/downloads/
    pause
)
