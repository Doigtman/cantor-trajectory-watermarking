@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
    where py >nul 2>nul
    if errorlevel 1 (
        python -m venv .venv || goto :python_error
    ) else (
        py -3 -m venv .venv || goto :python_error
    )
)
set "CANTOR_PY=.venv\Scripts\python.exe"
"%CANTOR_PY%" -c "import fastapi, uvicorn, multipart, numpy, scipy, PIL, cryptography" >nul 2>nul
if errorlevel 1 (
    "%CANTOR_PY%" -m pip install -r requirements.txt || goto :install_error
)
"%CANTOR_PY%" -m app.lancer
if errorlevel 1 goto :launch_error
exit /b 0

:python_error
echo Installez Python 3, puis relancez ce fichier.
goto :error
:install_error
echo Installation impossible. Verifiez la connexion et les messages ci-dessus.
goto :error
:launch_error
echo Cantor Label ne peut pas demarrer. Verifiez les messages ci-dessus.
:error
pause
exit /b 1
