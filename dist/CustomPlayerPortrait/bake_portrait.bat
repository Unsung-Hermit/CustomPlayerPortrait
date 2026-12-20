@echo off
setlocal
cd /d "%~dp0"
set "RC=1"

if exist "Resources\portrait.png" goto find_baker
if exist "Resources\portrait.jpg" goto find_baker
if exist "Resources\portrait.jpeg" goto find_baker
echo ERROR: Resources\portrait.png / portrait.jpg / portrait.jpeg not found.
echo Put your image in the Resources folder as portrait.png, portrait.jpg, or portrait.jpeg, then run this again.
goto end

:find_baker
if not exist "Tools\bake_portrait.exe" goto no_baker
"Tools\bake_portrait.exe"
set "RC=%ERRORLEVEL%"
goto end

:no_baker
echo ERROR: Tools\bake_portrait.exe not found. Reinstall the mod.

:end
echo.
pause
exit /b %RC%
