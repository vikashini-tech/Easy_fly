@echo off
title Easy Fly Airport Management System

echo ====================================
echo Easy Fly Airport Management System
echo ====================================
echo.
echo Starting the application in Chrome...
echo.

REM Try different possible Chrome installation paths
set CHROME_PATH=""

REM Check common Chrome installation paths
if exist "C:\Program Files\Google\Chrome\Application\chrome.exe" (
    set CHROME_PATH="C:\Program Files\Google\Chrome\Application\chrome.exe"
) else if exist "C:\Program Files (x86)\Google\Chrome\Application\chrome.exe" (
    set CHROME_PATH="C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"
) else if exist "%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe" (
    set CHROME_PATH="%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe"
) else (
    echo Chrome not found. Opening in default browser...
    start "" "login.html"
    goto end
)

REM Open the login page in Chrome
%CHROME_PATH% "%~dp0login.html"

echo.
echo ====================================
echo Application started successfully!
echo ====================================
echo.
echo Instructions:
echo 1. Login with any of these credentials:
echo    - admin / admin123
echo    - testuser / password123
echo    - johndoe / john123
echo    - janesmith / jane123
echo.
echo 2. Explore the features:
echo    - Interactive Airport Map with navigation
echo    - Flight Status tracking
echo    - AI Assistant for help
echo    - Emergency contacts
echo    - Special offers and deals
echo.
echo 3. The floating offers widget will appear on all pages
echo    (except login and offers pages)
echo.
echo Press any key to close this window...

:end
pause >nul
