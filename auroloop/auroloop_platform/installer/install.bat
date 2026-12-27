@echo off
setlocal
set "AUROLOOP_INSTALLER=%TEMP%\auroloop-install-%RANDOM%%RANDOM%%RANDOM%.ps1"
curl.exe --proto =https --proto-redir =https --tlsv1.2 -fsSL -o "%AUROLOOP_INSTALLER%" https://setup.agpt.co/install.ps1
if errorlevel 1 (
	del /f /q "%AUROLOOP_INSTALLER%" >nul 2>&1
	exit /b 1
)
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%AUROLOOP_INSTALLER%" %*
set "AUROLOOP_INSTALLER_EXIT=%ERRORLEVEL%"
del /f /q "%AUROLOOP_INSTALLER%" >nul 2>&1
exit /b %AUROLOOP_INSTALLER_EXIT%
