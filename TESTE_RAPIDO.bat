@echo off
chcp 65001 >nul
title Teste Rápido - Budget Master

cls
echo.
echo ╔══════════════════════════════════════════════════════════════════╗
echo ║                                                                  ║
echo ║    🧪 TESTE RÁPIDO - BUDGET MASTER                             ║
echo ║         Verifica se tudo está funcionando                       ║
echo ║                                                                  ║
echo ╚══════════════════════════════════════════════════════════════════╝
echo.

echo 🔍 Verificando instalações...
echo.

REM Testa Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python: NÃO INSTALADO
    set PYTHON_OK=0
) else (
    for /f "tokens=2" %%i in ('python --version') do echo ✅ Python: %%i
    set PYTHON_OK=1
)

REM Testa Node.js
node --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Node.js: NÃO INSTALADO
    set NODE_OK=0
) else (
    for /f "tokens=1" %%i in ('node --version') do echo ✅ Node.js: %%i
    set NODE_OK=1
)

REM Testa Yarn
call yarn --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Yarn: NÃO INSTALADO
    set YARN_OK=0
) else (
    for /f "tokens=1" %%i in ('yarn --version') do echo ✅ Yarn: %%i
    set YARN_OK=1
)

REM Testa PyInstaller
pip show pyinstaller >nul 2>&1
if errorlevel 1 (
    echo ❌ PyInstaller: NÃO INSTALADO
    set PYINST_OK=0
) else (
    echo ✅ PyInstaller: INSTALADO
    set PYINST_OK=1
)

echo.
echo 🔍 Verificando arquivos do projeto...
echo.

REM Verifica arquivos essenciais
if exist "backend\server.py" (
    echo ✅ backend\server.py
) else (
    echo ❌ backend\server.py FALTANDO
)

if exist "backend\database.py" (
    echo ✅ backend\database.py
) else (
    echo ❌ backend\database.py FALTANDO
)

if exist "backend\models.py" (
    echo ✅ backend\models.py
) else (
    echo ❌ backend\models.py FALTANDO
)

if exist "backend\budget_master_app.py" (
    echo ✅ backend\budget_master_app.py
) else (
    echo ❌ backend\budget_master_app.py FALTANDO
)

if exist "backend\budget_master.spec" (
    echo ✅ backend\budget_master.spec
) else (
    echo ❌ backend\budget_master.spec FALTANDO
)

if exist "frontend\package.json" (
    echo ✅ frontend\package.json
) else (
    echo ❌ frontend\package.json FALTANDO
)

if exist "frontend\src" (
    echo ✅ frontend\src\
) else (
    echo ❌ frontend\src\ FALTANDO
)

echo.
echo ═══════════════════════════════════════════════════════════════
echo  RESUMO
echo ═══════════════════════════════════════════════════════════════
echo.

if %PYTHON_OK%==1 if %NODE_OK%==1 if %YARN_OK%==1 (
    echo ✅ TUDO PRONTO PARA GERAR O EXECUTÁVEL!
    echo.
    echo 👉 Próximo passo: Execute GERAR_EXECUTAVEL.bat
) else (
    echo ❌ FALTAM DEPENDÊNCIAS!
    echo.
    echo Por favor, instale:
    if %PYTHON_OK%==0 echo    - Python 3.9+: https://www.python.org/downloads/
    if %NODE_OK%==0 echo    - Node.js 16+: https://nodejs.org/
    if %YARN_OK%==0 echo    - Yarn: npm install -g yarn
    if %PYINST_OK%==0 echo    - PyInstaller: pip install pyinstaller
)

echo.
echo ═══════════════════════════════════════════════════════════════
echo.
pause
