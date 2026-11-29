@echo off
setlocal
title One-Click GitHub Push - Smart-Treasure-Hunt-and-Event-Platform
color 0A

echo ============================================================
echo   Smart-Treasure-Hunt-and-Event-Platform : 1-Click Auto Push
echo ============================================================
echo.

cd /d "D:\event_treasure_hunt"

echo [1/3] Checking for changes and staging files...
git add .

echo [2/3] Committing changes...
git commit -m "update: automated sync %date% %time%" 2>nul || (
    echo No new changes to commit.
)

echo [3/3] Pushing to GitHub...
git push origin main

if %ERRORLEVEL% EQU 0 (
    echo.
    echo ============================================================
    echo   SUCCESS! Pushed to GitHub in 1 click!
    echo   https://github.com/Jainamsheth06/Smart-Treasure-Hunt-and-Event-Platform
    echo ============================================================
) else (
    echo.
    echo ============================================================
    echo   Push encountered an error. Please verify network connection.
    echo ============================================================
)

echo.
timeout /t 5
