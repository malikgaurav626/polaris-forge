@echo off
setlocal enabledelayedexpansion

echo =======================================
echo         Astra Forge - Point Sampler    
echo =======================================

IF NOT EXIST "venv" (
    echo [*] Virtual environment not found. Creating one...
    python -m venv venv
    call venv\Scripts\activate.bat
    echo [*] Installing dependencies...
    pip install -r requirements.txt
) ELSE (
    call venv\Scripts\activate.bat
)

echo.
echo Please provide the following configurations (Press ENTER to use defaults):
echo.

set "input_path="
set /p input_path="Input 3D Model Path or Directory [Leave blank to generate a test sphere]: "

set "output_path="
set /p output_path="Output Binary Path or Directory [default: output.bin or output_bins]: "

set "num_points=100000"
set /p num_points="Total number of points [default: 100000]: "

set "surface_ratio=0.8"
set /p surface_ratio="Surface sampling ratio (0.0 to 1.0) [default: 0.8]: "

echo.
echo =======================================
echo Forging Particles...
echo =======================================
echo.

if "%input_path%"=="" (
    venv\Scripts\python main.py --output "%output_path%" --num_points "%num_points%" --surface_ratio "%surface_ratio%"
) else (
    venv\Scripts\python main.py --input "%input_path%" --output "%output_path%" --num_points "%num_points%" --surface_ratio "%surface_ratio%"
)

if %ERRORLEVEL% EQU 0 (
    echo.
    echo [+] Success! Output saved to: %output_path%
) else (
    echo.
    echo [!] Pipeline encountered an error.
)

pause
