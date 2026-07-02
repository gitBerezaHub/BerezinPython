#!/bin/bash
cd "$(dirname "$0")"

if [ ! -d ".venv" ]; then
    python3 -m venv .venv
    .venv/bin/pip install "flask>=3.0" "sqlalchemy>=2.0" "pytelegrambotapi>=4.0" "pgzero>=1.2" "requests>=2.28"
fi

if [ -f ".env" ]; then
    source .env
fi

if [ -z "$BOT_TOKEN" ]; then
    read -p "Enter Telegram bot token: " BOT_TOKEN
    echo "BOT_TOKEN=$BOT_TOKEN" > .env
fi

export BOT_TOKEN

.venv/bin/python server.py &
SERVER_PID=$!

sleep 1

.venv/bin/python bot.py &
BOT_PID=$!

.venv/bin/pgzrun game.py

kill $SERVER_PID $BOT_PID 2>/dev/null
