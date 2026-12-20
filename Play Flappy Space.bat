@echo off
setlocal
cd /d "%~dp0"
set "PYGAME_HIDE_SUPPORT_PROMPT=1"
python -c "import pygame; assert hasattr(pygame.transform, 'scale_by')" >nul 2>&1
if not errorlevel 1 (
    python main.py
    if errorlevel 1 pause
    exit /b
)
py -3 -c "import pygame; assert hasattr(pygame.transform, 'scale_by')" >nul 2>&1
if not errorlevel 1 (
    py -3 main.py
    if errorlevel 1 pause
    exit /b
)
echo Flappy Space needs Python 3 and pygame-ce.
echo Install Python, then run this command in this folder:
echo python -m pip install -r requirements.txt
pause
