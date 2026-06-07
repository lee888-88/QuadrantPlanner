@echo off
chcp 65001 >nul
cd /d "%~dp0"
start "" "%~dp0planner\venv\Scripts\python.exe" "%~dp0planner\main.py"
