@echo off
setlocal
cd /d "%~dp0"
set "runtime=%USERPROFILE%\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"
if exist "%runtime%" (
    "%runtime%" "_source\generate.py" %*
) else (
    where py >nul 2>nul
    if errorlevel 1 (
        python "_source\generate.py" %*
    ) else (
        py -3 "_source\generate.py" %*
    )
)
if errorlevel 1 (
    echo Generation failed. See the error above.
    if "%~1"=="" pause
    exit /b 1
)
if "%~1"=="" pause
