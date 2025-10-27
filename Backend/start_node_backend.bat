@echo off
echo 🎵 AI Music Assistant Backend - Node.js Version
echo ===============================================

echo.
echo 📋 Starting Node.js backend (Python alternative)
echo.

cd node-backend

echo 📦 Installing dependencies...
call npm install

if %errorlevel% neq 0 (
    echo ❌ Failed to install dependencies
    echo.
    echo 📖 Make sure Node.js is installed from: https://nodejs.org/
    pause
    exit /b 1
)

echo.
echo 🚀 Starting backend server...
call npm start

if %errorlevel% neq 0 (
    echo ❌ Failed to start server
    pause
    exit /b 1
)
