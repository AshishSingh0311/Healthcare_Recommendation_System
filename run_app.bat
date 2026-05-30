@echo off
cd /d %~dp0

if not exist venv\Scripts\activate.bat (
    echo Creating Python virtual environment...
    python -m venv venv
    if errorlevel 1 (
        echo Failed to create virtual environment. Please verify Python is installed.
        pause
        exit /b 1
    )
)

call venv\Scripts\activate.bat
if exist requirements.txt (
    echo Installing dependencies from requirements.txt...
    python -m pip install --upgrade pip
    python -m pip install -r requirements.txt
) else (
    echo requirements.txt not found. Skipping dependency install.
)

echo Starting Streamlit app...
python -m streamlit run app.py
