@echo off
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0Lab\scripts\launcher.ps1"
exit /b %errorlevel%
