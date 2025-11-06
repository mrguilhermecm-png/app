@echo off
chcp 65001 >nul
title Gerando Executável do Budget Master

cls
echo.
echo ╔══════════════════════════════════════════════════════════════════╗
echo ║                                                                  ║
echo ║    📦 GERADOR DE EXECUTÁVEL - BUDGET MASTER                    ║
echo ║         Cria um único arquivo .exe com tudo embutido            ║
echo ║                                                                  ║
echo ╚══════════════════════════════════════════════════════════════════╝
echo.

REM Verifica Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python não encontrado! Instale Python 3.9+ primeiro.
    pause
    exit /b 1
)

echo ✅ Python encontrado
echo.

REM Vai para a pasta do backend
cd /d "%~dp0backend"

echo 📦 Instalando dependências...
pip install --quiet --upgrade pip
pip install --quiet -r requirements.txt
pip install --quiet pyinstaller

if errorlevel 1 (
    echo ❌ Erro ao instalar dependências
    pause
    exit /b 1
)

echo.
echo 🔨 Compilando frontend React...
cd ..\frontend
call yarn build

if errorlevel 1 (
    echo ❌ Erro ao compilar frontend
    pause
    exit /b 1
)

echo.
echo 📦 Gerando executável (isso pode demorar 5-10 minutos)...
cd ..\backend
pyinstaller budget_master.spec --clean --noconfirm

if errorlevel 1 (
    echo ❌ Erro ao gerar executável
    pause
    exit /b 1
)

echo.
echo ╔══════════════════════════════════════════════════════════════════╗
echo ║                                                                  ║
echo ║    ✅ EXECUTÁVEL CRIADO COM SUCESSO!                           ║
echo ║                                                                  ║
echo ║    📁 Localização: backend\dist\BudgetMaster\                  ║
echo ║    📄 Executável: BudgetMaster.exe                             ║
echo ║                                                                  ║
echo ║    Para testar:                                                 ║
echo ║    1. Vá para: backend\dist\BudgetMaster\                      ║
echo ║    2. Clique duas vezes em: BudgetMaster.exe                   ║
echo ║                                                                  ║
echo ╚══════════════════════════════════════════════════════════════════╝
echo.
echo Pressione qualquer tecla para abrir a pasta do executável...
pause >nul
explorer "dist\BudgetMaster"
