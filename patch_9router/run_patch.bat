@echo off
title 9router TokenHarbor Patch
echo ===================================================
echo     9router TokenHarbor (tokenbor) Patch
echo ===================================================
echo.
python apply_patch.py %*
echo.
echo Selesai. Silakan restart server 9router jika sedang berjalan.
pause
