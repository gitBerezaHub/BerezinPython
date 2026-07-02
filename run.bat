@echo off
cd /d "%~dp0"

if not exist ".venv" (
    python -m venv .venv
    .venv\Scripts\pip install "flask>=3.0" "sqlalchemy>=2.0" "pytelegrambotapi>=4.0" "pgzero>=1.2" "requests>=2.28"
)

start "Cat Game Server" .venv\Scripts\python server.py
timeout /t 1 /nobreak >nul
start "Cat Game Bot" .venv\Scripts\python bot.py
.venv\Scripts\pgzrun game.py
