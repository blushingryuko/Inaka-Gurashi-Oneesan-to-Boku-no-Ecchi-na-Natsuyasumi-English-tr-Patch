@echo off
chcp 65001 >nul
setlocal
echo === Country Life (v3.0.2) - Restore Original Japanese Files ===
echo.
set "TARGET=%~1"
if "%TARGET%"=="" (
    if exist "data\System.json" (
        set "TARGET=%CD%"
    ) else (
        set /p TARGET="Drag and drop your game folder here (or paste path) and press Enter: "
    )
)
set "TARGET=%TARGET:"=%"
python "%~dp0apply_patch.py" "%TARGET%" --restore
echo.
pause
