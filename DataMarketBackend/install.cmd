@echo off
echo ============================================
echo FastUMI API Installation Script
echo ============================================
echo.

:: Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Error: Python is not installed or not in PATH
    echo Please install Python 3.10+ from https://www.python.org/
    pause
    exit /b 1
)

:: Check if pip is installed
pip --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Error: pip is not installed
    pause
    exit /b 1
)

echo Creating virtual environment...
python -m venv venv
if %errorlevel% neq 0 (
    echo Error: Failed to create virtual environment
    pause
    exit /b 1
)

echo Activating virtual environment...
call venv\Scripts\activate.bat
if %errorlevel% neq 0 (
    echo Error: Failed to activate virtual environment
    pause
    exit /b 1
)

echo Upgrading pip...
pip install --upgrade pip -i https://pypi.tuna.tsinghua.edu.cn/simple

echo Installing dependencies...
pip install -i https://pypi.tuna.tsinghua.edu.cn/simple -r requirements.txt

echo.
echo ============================================
echo Installation completed successfully!
echo ============================================
echo.
echo To start the application:
echo   1. Run: venv\Scripts\activate.bat
echo   2. Run: uvicorn app.main:app --host 0.0.0.0 --port 8000
echo.
echo Or use Docker:
echo   docker-compose up -d
echo.
pause