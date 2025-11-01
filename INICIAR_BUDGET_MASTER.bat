@echo off
chcp 65001 >nul
title Budget Master - Sistema de Controle Financeiro

cls
echo.
echo ╔══════════════════════════════════════════════════════════════════╗
echo ║                                                                  ║
echo ║    💰 BUDGET MASTER - SISTEMA DE CONTROLE FINANCEIRO           ║
echo ║                  Versão 2.0 - SQLite Edition                    ║
echo ║                                                                  ║
echo ╚══════════════════════════════════════════════════════════════════╝
echo.
echo 🚀 Iniciando o sistema...
echo.

REM Verifica se Python está instalado
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ ERRO: Python não encontrado!
    echo.
    echo Por favor, instale o Python 3.9+ de: https://www.python.org/downloads/
    echo.
    pause
    exit /b 1
)

REM Verifica se Node.js está instalado
node --version >nul 2>&1
if errorlevel 1 (
    echo ❌ ERRO: Node.js não encontrado!
    echo.
    echo Por favor, instale o Node.js 16+ de: https://nodejs.org/
    echo.
    pause
    exit /b 1
)

echo ✅ Python encontrado
echo ✅ Node.js encontrado
echo.

REM Navega para o diretório do backend
cd /d "%~dp0backend"

echo 📦 Verificando dependências do backend...
if not exist "venv\" (
    echo 🔧 Criando ambiente virtual Python...
    python -m venv venv
)

call venv\Scripts\activate.bat

REM Instala dependências se necessário
if not exist "venv\Lib\site-packages\fastapi\" (
    echo 📥 Instalando dependências do backend...
    pip install -q --upgrade pip
    pip install -q -r requirements.txt
) else (
    echo ✅ Dependências do backend já instaladas
)

echo.
echo 🎯 Iniciando servidor backend...
start /B cmd /c "venv\Scripts\python.exe -m uvicorn server:app --host 127.0.0.1 --port 8001 > backend.log 2>&1"

REM Aguarda o backend iniciar
timeout /t 3 /nobreak >nul

REM Navega para o diretório do frontend
cd /d "%~dp0frontend"

echo.
echo 📦 Verificando dependências do frontend...

if not exist "node_modules\" (
    echo 📥 Instalando dependências do frontend...
    call npm install
) else (
    echo ✅ Dependências do frontend já instaladas
)

echo.
echo 🎯 Iniciando interface web...
echo.
echo ═══════════════════════════════════════════════════════════════
echo  🌐 O Budget Master abrirá automaticamente no seu navegador
echo  📍 URL: http://localhost:3000
echo  
echo  ⚠️  NÃO FECHE ESTA JANELA!
echo  💡 Para parar o sistema, pressione Ctrl+C
echo ═══════════════════════════════════════════════════════════════
echo.

REM Aguarda um pouco antes de abrir o navegador
timeout /t 5 /nobreak >nul

REM Abre o navegador automaticamente
start http://localhost:3000

REM Inicia o frontend
call npm start

REM Quando o usuário fechar, limpa processos
taskkill /F /IM python.exe /FI "WINDOWTITLE eq Budget Master*" >nul 2>&1
taskkill /F /IM node.exe /FI "WINDOWTITLE eq Budget Master*" >nul 2>&1
