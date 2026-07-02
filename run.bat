@echo off
cd /d "%~dp0"

if not exist ".venv" (
    python -m venv .venv
    .venv\Scripts\pip install "flask>=3.0" "sqlalchemy>=2.0" "pytelegrambotapi>=4.0" "pgzero>=1.2" "requests>=2.28"
)

if exist ".env" (
    for /f "tokens=1,2 delims==" %%a in (.env) do set %%a=%%b
)

if "%BOT_TOKEN%"=="" (
    set /p BOT_TOKEN="Enter Telegram bot token: "
    echo BOT_TOKEN=%BOT_TOKEN% > .env
)

start "Cat Game Server" .venv\Scripts\python server.py
timeout /t 1 /nobreak >nul
start "Cat Game Bot" cmd /c "set BOT_TOKEN=%BOT_TOKEN% && .venv\Scripts\python bot.py"
.venv\Scripts\pgzrun game.py
