@echo off
setlocal EnableExtensions DisableDelayedExpansion
cd /d "%~dp0" || exit /b 1
set "RC=1"
where docker >nul 2>&1
if errorlevel 1 (
    echo Docker CLI not found. Install and start Docker Desktop.
    goto finish
)
docker info >nul 2>&1
if errorlevel 1 (
    echo Docker engine is unavailable. Start Docker Desktop and try again.
    goto finish
)
docker compose version >nul 2>&1
if errorlevel 1 (
    echo Docker Compose v2 is required.
    goto finish
)
py -3 -c "import sys; sys.exit(0 if sys.version_info.major == 3 else 1)" >nul 2>&1
if not errorlevel 1 (
    goto use_py
)
python -c "import sys; sys.exit(0 if sys.version_info.major == 3 else 1)" >nul 2>&1
if errorlevel 1 (
    echo Python 3 not found. Install Python and enable PATH.
    goto finish
)
python "%~dp0deploy.py"
set "RC=%ERRORLEVEL%"
goto finish
:use_py
py -3 "%~dp0deploy.py"
set "RC=%ERRORLEVEL%"
:finish
if "%RC%"=="0" (
    echo Deployment healthy: http://localhost:8000
    echo Container health check passed.
) else (
    echo Deployment or health check failed, or prerequisite missing. Exit code: %RC%
)
if /i not "%~1"=="--no-pause" pause
exit /b %RC%
