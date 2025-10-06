@echo off
echo Starting QuMail Demo Services...
echo.

echo Starting Key Manager Emulator (KME)...
start "QuMail KME" cmd /k "C:/Users/saura/AppData/Local/Microsoft/WindowsApps/python3.12.exe kme.py"

echo Waiting 3 seconds...
timeout /t 3 /nobreak >nul

echo Starting Message Server...
start "QuMail Message Server" cmd /k "C:/Users/saura/AppData/Local/Microsoft/WindowsApps/python3.12.exe msg_server.py"

echo Waiting 3 seconds...
timeout /t 3 /nobreak >nul

echo.
echo =================================================
echo  QuMail Demo Services Started!
echo =================================================
echo.
echo Services running:
echo   - KME (Key Manager): http://localhost:5000
echo   - Message Server: http://localhost:6000
echo.
echo To start clients:
echo   1. Open new terminal: python qumail_client.py alice
echo   2. Open new terminal: python qumail_client.py bob
echo.
echo To test system:
echo   python test_system.py
echo.
echo Press any key to exit...
pause >nul