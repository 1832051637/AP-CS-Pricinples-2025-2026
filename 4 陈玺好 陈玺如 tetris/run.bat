@echo off
chcp 65001 >nul
cd /d "%~dp0"
set PYTHONUTF8=1
set PYTHONIOENCODING=utf-8

python -c "import pygame" >nul 2>nul
if errorlevel 1 (
  echo [提示] 未检测到 pygame，正在安装...
  python -m pip install -r requirements.txt
)

python tetris.py
pause
