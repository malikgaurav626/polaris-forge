@echo off
setlocal enabledelayedexpansion

:: Create ESC character for ANSI colors
for /F %%a in ('echo prompt $E ^| cmd') do set "ESC=%%a"

set "PINK=%ESC%[38;2;255;51;102m"
set "TEAL=%ESC%[38;2;0;255;204m"
set "DIM_TEAL=%ESC%[38;2;0;100;100m"
set "NC=%ESC%[0m"
set "BOLD=%ESC%[1m"

cls
echo %TEAL%╔════════════════════════════════════════════════════════════╗%NC%
echo %TEAL%║ %PINK%%BOLD%P O L A R I S   F O R G E%NC%                                  %TEAL%║%NC%
echo %TEAL%║ %DIM_TEAL%v2.0 // POINT CLOUD GENERATOR CLI%NC%                          %TEAL%║%NC%
echo %TEAL%╠════════════════════════════════════════════════════════════╣%NC%
echo %TEAL%║ %NC%SYSTEM STATUS: %PINK%ONLINE%NC%                                      %TEAL%║%NC%
echo %TEAL%╚════════════════════════════════════════════════════════════╝%NC%
echo.

:: Setup environment if it doesn't exist
IF NOT EXIST "venv" (
    echo %DIM_TEAL%[SYS] INIT VIRTUAL ENVIRONMENT...%NC%
    python -m venv venv
    call venv\Scripts\activate.bat
    echo %DIM_TEAL%[SYS] INSTALLING DEPENDENCIES...%NC%
    pip install -r requirements.txt >nul 2>&1
) ELSE (
    call venv\Scripts\activate.bat
)

echo %TEAL%[?] CONFIGURATION PROTOCOL INITIATED%NC%
echo %DIM_TEAL%──────────────────────────────────────────────────────────────%NC%

set "input_path="
set /p input_path="%PINK%» %NC%TARGET MESH PATH [dir/file/blank=test]: %TEAL%"

set "output_path="
set /p output_path="%NC%%PINK%» %NC%OUTPUT DESTINATION [default: output.bin]: %TEAL%"

set "num_points=100000"
set /p num_points="%NC%%PINK%» %NC%PARTICLE COUNT [default: 100000]: %TEAL%"

set "surface_ratio=0.8"
set /p surface_ratio="%NC%%PINK%» %NC%SURFACE SAMPLING RATIO [0.0 - 1.0, default: 0.8]: %TEAL%"

echo %NC%%DIM_TEAL%──────────────────────────────────────────────────────────────%NC%
echo %PINK%[!] INITIATING FORGE SEQUENCE...%NC%
echo.

if "%input_path%"=="" (
    venv\Scripts\python main.py --output "%output_path%" --num_points "%num_points%" --surface_ratio "%surface_ratio%"
) else (
    venv\Scripts\python main.py --input "%input_path%" --output "%output_path%" --num_points "%num_points%" --surface_ratio "%surface_ratio%"
)

if %ERRORLEVEL% EQU 0 (
    echo.
    echo %TEAL%╔════════════════════════════════════════════════════════════╗%NC%
    echo %TEAL%║ %PINK%FORGE COMPLETE!%NC%                                            %TEAL%║%NC%
    echo %TEAL%╚════════════════════════════════════════════════════════════╝%NC%
    echo.
) else (
    echo.
    echo %PINK%[!] CRITICAL FAILURE IN FORGE PIPELINE.%NC%
    echo.
)

pause
