@echo off
echo ========================================
echo   INSTALACAO AUTOMATICA - Budget Master
echo ========================================
echo.

echo [1/4] Verificando Python...
python --version
if %errorlevel% neq 0 (
    echo ERRO: Python nao encontrado!
    echo Baixe em: https://www.python.org/downloads/
    pause
    exit
)
echo OK!
echo.

echo [2/4] Instalando bibliotecas do Backend...
cd backend
pip install -r requirements_SIMPLES.txt
if %errorlevel% neq 0 (
    echo ERRO ao instalar bibliotecas Python!
    pause
    exit
)
echo OK!
echo.

echo [3/4] Verificando Node.js...
cd ..
node --version
if %errorlevel% neq 0 (
    echo ERRO: Node.js nao encontrado!
    echo Baixe em: https://nodejs.org/
    pause
    exit
)
echo OK!
echo.

echo [4/4] Instalando bibliotecas do Frontend...
cd frontend
call npm install
if %errorlevel% neq 0 (
    echo ERRO ao instalar bibliotecas JavaScript!
    pause
    exit
)
echo OK!
echo.

cd ..
echo ========================================
echo   INSTALACAO CONCLUIDA COM SUCESSO!
echo ========================================
echo.
echo Para iniciar o sistema, execute:
echo   1. INICIAR_BACKEND.bat
echo   2. INICIAR_FRONTEND.bat
echo.
pause
