@echo off
chcp 65001 >nul
title Library Launcher

cd /d "C:\Users\Allximik\Desktop\book_manager"

echo Starting server...
start "Server" cmd /k "call venv\Scripts\activate && python run_server.py"

timeout /t 2 >nul

echo Starting client...
start "Client" cmd /k "call venv\Scripts\activate && python run_gui.py"

exit