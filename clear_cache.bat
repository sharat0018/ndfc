@echo off
echo Clearing all caches...

REM Kill all node processes
taskkill /f /im node.exe 2>nul

REM Clear browser cache locations
echo Clearing Chrome cache...
rd /s /q "%LOCALAPPDATA%\Google\Chrome\User Data\Default\Cache" 2>nul
rd /s /q "%LOCALAPPDATA%\Google\Chrome\User Data\Default\Code Cache" 2>nul

echo Clearing Edge cache...
rd /s /q "%LOCALAPPDATA%\Microsoft\Edge\User Data\Default\Cache" 2>nul

REM Clear npm cache
cd EY-TECH
npm cache clean --force

REM Clear Vite cache
rd /s /q node_modules\.vite 2>nul
rd /s /q dist 2>nul

echo Cache cleared. Now restart frontend manually.
pause