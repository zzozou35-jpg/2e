@echo off
echo 🤖 Starting Gaming Quiz Bot...
echo ==============================

REM Check if .env exists
if not exist .env (
    echo ⚠️  Warning: .env file not found!
    echo Creating .env from template...
    copy .env.example .env
    echo.
    echo ❌ Please edit .env and add your Discord token:
    echo    DISCORD_TOKEN=your_token_here
    echo.
    echo Get your token from: https://discord.com/developers/applications
    pause
    exit /b 1
)

REM Check if virtual environment exists
if not exist venv (
    echo 📦 Creating virtual environment...
    python -m venv venv
)

REM Activate virtual environment
echo 🔄 Activating virtual environment...
call venv\Scripts\activate.bat

REM Install dependencies
echo 📥 Installing dependencies...
pip install -r requirements.txt --quiet

REM Create data directory
if not exist data mkdir data

REM Run the bot
echo.
echo 🚀 Launching bot...
echo ==============================
echo.
python main.py

pause
