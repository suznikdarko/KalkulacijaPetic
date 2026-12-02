@echo off
cd /d "%~dp0"
echo =======================================================
echo   GRADNJA ZalogaMateriala.exe (PyInstaller)
echo =======================================================
python -m PyInstaller --noconfirm --onefile --noconsole --name "ZalogaMateriala" --distpath "." zaloga_launcher.py
if errorlevel 1 (
    echo.
    echo NAPAKA pri gradnji ZalogaMateriala.exe!
    pause
    exit /b 1
)
echo.
echo USPESNO! Datoteka ZalogaMateriala.exe je pripravljena v tej mapi.
pause
