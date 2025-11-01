@echo off
chcp 65001 >nul
title Budget Master - Instalador Simples

cls
echo.
echo ╔══════════════════════════════════════════════════════════════════╗
echo ║                                                                  ║
echo ║    💰 INSTALADOR - BUDGET MASTER v2.0                          ║
echo ║         Sistema de Controle Financeiro Offline                  ║
echo ║                                                                  ║
echo ╚══════════════════════════════════════════════════════════════════╝
echo.
echo Este instalador irá:
echo   ✅ Verificar Python e Node.js
echo   ✅ Instalar todas as dependências
echo   ✅ Configurar o banco de dados SQLite
echo   ✅ Preparar o sistema para uso
echo.
pause
echo.

REM Verifica Python
echo 🔍 Verificando Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python não encontrado!
    echo.
    echo 📥 BAIXE E INSTALE:
    echo    https://www.python.org/ftp/python/3.10.11/python-3.10.11-amd64.exe
    echo.
    echo ⚠️  IMPORTANTE: Marque a opção "Add Python to PATH" durante a instalação
    echo.
    pause
    exit /b 1
) else (
    for /f "tokens=2" %%i in ('python --version') do set PYTHON_VERSION=%%i
    echo ✅ Python !PYTHON_VERSION! instalado
)

REM Verifica Node.js
echo 🔍 Verificando Node.js...
node --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Node.js não encontrado!
    echo.
    echo 📥 BAIXE E INSTALE:
    echo    https://nodejs.org/dist/v16.20.2/node-v16.20.2-x64.msi
    echo.
    pause
    exit /b 1
) else (
    for /f "tokens=1" %%i in ('node --version') do set NODE_VERSION=%%i
    echo ✅ Node.js !NODE_VERSION! instalado
)

echo.
echo ═══════════════════════════════════════════════════════════════
echo  INSTALAÇÃO INICIADA
echo ═══════════════════════════════════════════════════════════════
echo.

REM Instala dependências do backend
echo 📦 [1/3] Instalando backend...
cd /d "%~dp0backend"

if not exist "venv\" (
    python -m venv venv
)

call venv\Scripts\activate.bat
pip install --quiet --upgrade pip
pip install --quiet -r requirements.txt

if errorlevel 1 (
    echo ❌ Erro ao instalar dependências do backend
    pause
    exit /b 1
)
echo ✅ Backend instalado com sucesso!

REM Inicializa o banco de dados
echo.
echo 🗄️  [2/3] Configurando banco de dados SQLite...
python -c "from database import Base, engine; Base.metadata.create_all(bind=engine); print('✅ Banco de dados criado!')"

REM Instala dependências do frontend
echo.
echo 📦 [3/3] Instalando frontend (pode demorar alguns minutos)...
cd /d "%~dp0frontend"
call npm install --quiet

if errorlevel 1 (
    echo ❌ Erro ao instalar dependências do frontend
    pause
    exit /b 1
)
echo ✅ Frontend instalado com sucesso!

echo.
echo ╔══════════════════════════════════════════════════════════════════╗
echo ║                                                                  ║
echo ║    ✅ INSTALAÇÃO CONCLUÍDA COM SUCESSO!                         ║
echo ║                                                                  ║
echo ║    Para iniciar o Budget Master:                                ║
echo ║    📌 Clique duas vezes em: INICIAR_BUDGET_MASTER.bat          ║
echo ║                                                                  ║
echo ║    🗄️  Banco de dados: backend\budget_master.db                ║
echo ║    📁 Faça backup deste arquivo regularmente!                   ║
echo ║                                                                  ║
echo ╚══════════════════════════════════════════════════════════════════╝
echo.
pause
