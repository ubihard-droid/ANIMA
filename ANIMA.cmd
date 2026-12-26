@echo off
setlocal
pushd "%~dp0" || exit /b 1
if "%~1"=="" (
    python render.py --listar
    pause
) else (
    python render.py %*
)
set "rc=%errorlevel%"
popd
exit /b %rc%
