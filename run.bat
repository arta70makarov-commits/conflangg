@echo off
setlocal
if "%~1"=="" (
    echo использование: run.bat FILE 1>&2
    exit /b 2
)
set "PYTHONPATH=%~dp0src"
python -m conf_lang --input %~1
