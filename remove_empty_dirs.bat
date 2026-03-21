@echo off
setlocal enabledelayedexpansion
set "ROOT=C:\Users\sheha\OneDrive\Documents\Dyson Sphere Program\Blueprint"
if not exist "%ROOT%" (echo Path not found: %ROOT% & exit /b 1)
cd /d "%ROOT%"
:again
set "FOUND=0"
for /f "delims=" %%d in ('dir /ad /b /s 2^>nul') do (
  dir /ad /b "%%d" 2^>nul | findstr . >nul
  if errorlevel 1 (
    set "ONLY=" & set "CNT=0"
    for /f "delims=" %%f in ('dir /b "%%d" 2^>nul') do set "ONLY=%%f" & set /a CNT+=1
    if !CNT! equ 0 (
      rd "%%d" 2>nul && echo Removed: %%d && set "FOUND=1"
    ) else if !CNT! equ 1 (
      echo !ONLY! | findstr /b "_intro_" >nul && rd /s /q "%%d" 2>nul && echo Removed: %%d && set "FOUND=1"
    )
  )
)
if "!FOUND!"=="1" goto again
echo Done.
