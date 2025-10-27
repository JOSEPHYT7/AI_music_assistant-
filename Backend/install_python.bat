@echo off
echo 🐍 Python Installation Helper
echo ============================

echo.
echo 📋 This script will help you install Python properly
echo.

echo 🔍 Checking current Python installation...
python --version >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ Python is already installed!
    python --version
    echo.
    echo 🚀 Testing pip...
    pip --version >nul 2>&1
    if %errorlevel% equ 0 (
        echo ✅ pip is working!
        pip --version
        echo.
        echo 🎯 Python is ready to use!
        goto :setup_backend
    ) else (
        echo ❌ pip is not working
        goto :fix_pip
    )
) else (
    echo ❌ Python is not installed or not in PATH
    goto :install_python
)

:install_python
echo.
echo 📥 Installing Python...
echo.
echo 📖 Please follow these steps:
echo 1. Go to: https://www.python.org/downloads/
echo 2. Download Python 3.11 or 3.12
echo 3. Run the installer
echo 4. IMPORTANT: Check "Add Python to PATH"
echo 5. Click "Install Now"
echo.
echo ⏳ After installation, press any key to continue...
pause >nul

echo 🔍 Testing Python installation...
python --version >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ Python installed successfully!
    python --version
    goto :setup_backend
) else (
    echo ❌ Python still not found
    echo.
    echo 🔧 Trying alternative methods...
    py --version >nul 2>&1
    if %errorlevel% equ 0 (
        echo ✅ Python launcher found!
        py --version
        echo.
        echo 💡 Use 'py' instead of 'python' commands
        goto :setup_backend
    ) else (
        echo ❌ Python installation failed
        echo.
        echo 📖 Manual installation required:
        echo 1. Download from: https://www.python.org/downloads/
        echo 2. Install with "Add Python to PATH" checked
        echo 3. Restart Command Prompt
        echo 4. Run this script again
        pause
        exit /b 1
    )
)

:fix_pip
echo.
echo 🔧 Fixing pip...
python -m ensurepip --upgrade
if %errorlevel% equ 0 (
    echo ✅ pip fixed!
    goto :setup_backend
) else (
    echo ❌ pip fix failed
    echo.
    echo 📖 Manual fix required:
    echo 1. Download get-pip.py from: https://bootstrap.pypa.io/get-pip.py
    echo 2. Run: python get-pip.py
    pause
    exit /b 1
)

:setup_backend
echo.
echo 🚀 Setting up AI Music Assistant Backend...
echo.

echo 📦 Upgrading pip...
python -m pip install --upgrade pip

echo 📦 Installing backend dependencies...
pip install fastapi uvicorn python-multipart pydantic

echo.
echo ✅ Python backend setup complete!
echo.
echo 🎯 Next steps:
echo 1. Start backend: python simple_server.py
echo 2. Test API: http://localhost:8000/docs
echo 3. Start frontend: npm start (in Frontend folder)
echo.
echo 🚀 Ready to start the backend? (y/n)
set /p choice="Enter your choice: "
if /i "%choice%"=="y" (
    echo.
    echo 🎵 Starting AI Music Assistant Backend...
    python simple_server.py
) else (
    echo.
    echo 📖 To start manually:
    echo cd "D:\AI Music Assistan\Backend"
    echo python simple_server.py
    echo.
    pause
)

echo.
echo 🎉 Python installation and setup complete!
pause
