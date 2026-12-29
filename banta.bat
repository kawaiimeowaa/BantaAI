@echo off
chcp 65001 >nul
title Banta AI
color 0D

cd /d "%~dp0"
".venv\Scripts\python.exe" "models\qwen.py"

pause
