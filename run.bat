@echo off
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (
    set "PYTHON=python"
) else (
    set "PYTHON=py"
)
%PYTHON% -m pip install -r requirements.txt
if errorlevel 1 (
    echo Could not install Flask. Check that Python and internet access are available.
    pause
    exit /b 1
)
echo.
echo Open http://127.0.0.1:5000 in your browser.
echo Press Ctrl+C in this window to stop the app.
%PYTHON% app.py
pause
