@echo off
chcp 65001 >nul
title Criando Pacote Distribuível - Budget Master

cls
echo.
echo ╔══════════════════════════════════════════════════════════════════╗
echo ║                                                                  ║
echo ║    📦 CRIANDO PACOTE PARA DISTRIBUIÇÃO                         ║
echo ║         Budget Master v2.0 - SQLite Edition                     ║
echo ║                                                                  ║
echo ╚══════════════════════════════════════════════════════════════════╝
echo.

set DIST_FOLDER=BudgetMaster_v2.0_Distribuivel
set TODAY=%DATE:~6,4%%DATE:~3,2%%DATE:~0,2%

echo 🗂️  Criando pasta de distribuição...
if exist "%DIST_FOLDER%" rmdir /s /q "%DIST_FOLDER%"
mkdir "%DIST_FOLDER%"

echo 📋 Copiando arquivos essenciais...

REM Copiar scripts principais
copy "INICIAR_BUDGET_MASTER.bat" "%DIST_FOLDER%\" >nul
copy "INSTALAR_BUDGET_MASTER.bat" "%DIST_FOLDER%\" >nul
copy "LEIA_PRIMEIRO.txt" "%DIST_FOLDER%\" >nul
copy "README.md" "%DIST_FOLDER%\" >nul

REM Copiar backend (sem node_modules e venv)
echo 🔧 Copiando Backend...
mkdir "%DIST_FOLDER%\backend"
xcopy "backend\*.py" "%DIST_FOLDER%\backend\" /Y >nul
xcopy "backend\requirements.txt" "%DIST_FOLDER%\backend\" /Y >nul
xcopy "backend\.env" "%DIST_FOLDER%\backend\" /Y >nul

REM Copiar frontend (sem node_modules)
echo 🎨 Copiando Frontend...
mkdir "%DIST_FOLDER%\frontend"
xcopy "frontend\src" "%DIST_FOLDER%\frontend\src\" /E /I /Y >nul
xcopy "frontend\public" "%DIST_FOLDER%\frontend\public\" /E /I /Y >nul
xcopy "frontend\package.json" "%DIST_FOLDER%\frontend\" /Y >nul
xcopy "frontend\*.config.js" "%DIST_FOLDER%\frontend\" /Y >nul
xcopy "frontend\.env" "%DIST_FOLDER%\frontend\" /Y >nul
xcopy "frontend\*.json" "%DIST_FOLDER%\frontend\" /Y >nul

echo.
echo ✅ Pacote criado em: %DIST_FOLDER%\
echo.
echo 📦 Agora você pode:
echo    1. Compactar a pasta "%DIST_FOLDER%" em ZIP
echo    2. Distribuir para outros usuários
echo    3. Os usuários devem executar INSTALAR_BUDGET_MASTER.bat
echo.
echo 💡 Tamanho aproximado do ZIP: 2-5 MB
echo.
pause
