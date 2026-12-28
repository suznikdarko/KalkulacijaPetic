@echo off
cd /d "%~dp0"
echo =======================================================
echo   Zagon Playwright testov v VIDNEM brskalniku (Headed)
echo =======================================================
python -m pytest --headed-browser --slow-mo=150
set EXIT_CODE=%ERRORLEVEL%
echo.
if %EXIT_CODE% equ 0 (
    echo VSI TESTI SO USPESNO OPRAVLJENI!
) else (
    echo NEKATERI TESTI SO SPODLETELI ^(koda %EXIT_CODE%^).
)
echo.
echo Okno bo ostalo odprto, dokler ga ne zaprete ^(X^).
cmd /k
