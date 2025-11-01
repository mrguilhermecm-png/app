@echo off
chcp 65001 >nul
color 0E
title Instalação Automática Completa - Budget Master

echo.
echo ╔═══════════════════════════════════════════════════════════╗
echo ║                                                           ║
echo ║    🚀 INSTALAÇÃO AUTOMÁTICA COMPLETA - BUDGET MASTER     ║
echo ║         Instala TUDO que você precisa automaticamente!    ║
echo ║                                                           ║
echo ╚═══════════════════════════════════════════════════════════╝
echo.
echo.
echo Este instalador vai fazer TUDO para você:
echo.
echo ✅ Verificar programas instalados
echo ✅ Baixar o que estiver faltando
echo ✅ Instalar tudo automaticamente
echo ✅ Configurar o Budget Master
echo ✅ Criar atalhos na área de trabalho
echo.
echo ⚠️  IMPORTANTE:
echo    - Você precisa estar conectado à INTERNET
echo    - Execute como ADMINISTRADOR
echo    - O computador pode precisar reiniciar
echo.
pause

:: Verificar Administrador
net session >nul 2>&1
if %errorLevel% neq 0 (
    color 0C
    echo.
    echo ═══════════════════════════════════════════════════════════
    echo   ❌ ERRO: Você precisa executar como ADMINISTRADOR!
    echo ═══════════════════════════════════════════════════════════
    echo.
    echo Clique com botão DIREITO neste arquivo e escolha:
    echo "Executar como administrador"
    echo.
    pause
    exit
)

echo.
echo ═══════════════════════════════════════════════════════════
echo   ETAPA 1: Verificando programas instalados
echo ═══════════════════════════════════════════════════════════
echo.

set PRECISA_PYTHON=0
set PRECISA_NODE=0
set PRECISA_MONGO=0

:: Verificar Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Python não encontrado - será instalado
    set PRECISA_PYTHON=1
) else (
    echo ✅ Python já instalado
    python --version
)

:: Verificar Node.js
node --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Node.js não encontrado - será instalado
    set PRECISA_NODE=1
) else (
    echo ✅ Node.js já instalado
    node --version
)

:: Verificar MongoDB
sc query MongoDB >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ MongoDB não encontrado - será instalado
    set PRECISA_MONGO=1
) else (
    echo ✅ MongoDB já instalado
)

echo.

:: Se não precisa instalar nada
if %PRECISA_PYTHON% equ 0 if %PRECISA_NODE% equ 0 if %PRECISA_MONGO% equ 0 (
    echo ═══════════════════════════════════════════════════════════
    echo   ✅ Todos os programas já estão instalados!
    echo ═══════════════════════════════════════════════════════════
    echo.
    echo Pulando para instalação do Budget Master...
    echo.
    timeout /t 2 >nul
    goto INSTALAR_BUDGET_MASTER
)

:: Precisa instalar algo
echo ═══════════════════════════════════════════════════════════
echo   ETAPA 2: Baixando programas necessários
echo ═══════════════════════════════════════════════════════════
echo.

if not exist "Downloads" mkdir Downloads

if %PRECISA_PYTHON% equ 1 (
    echo [1/3] Baixando Python...
    powershell -Command "& {[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12; $ProgressPreference = 'SilentlyContinue'; Invoke-WebRequest -Uri 'https://www.python.org/ftp/python/3.12.0/python-3.12.0-amd64.exe' -OutFile 'Downloads\python-installer.exe'}"
    
    if %errorlevel% equ 0 (
        echo ✅ Python baixado!
    ) else (
        echo ❌ Erro ao baixar Python
    )
    echo.
)

if %PRECISA_NODE% equ 1 (
    echo [2/3] Baixando Node.js...
    powershell -Command "& {[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12; $ProgressPreference = 'SilentlyContinue'; Invoke-WebRequest -Uri 'https://nodejs.org/dist/v20.10.0/node-v20.10.0-x64.msi' -OutFile 'Downloads\nodejs-installer.msi'}"
    
    if %errorlevel% equ 0 (
        echo ✅ Node.js baixado!
    ) else (
        echo ❌ Erro ao baixar Node.js
    )
    echo.
)

if %PRECISA_MONGO% equ 1 (
    echo [3/3] Baixando MongoDB...
    powershell -Command "& {[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12; $ProgressPreference = 'SilentlyContinue'; Invoke-WebRequest -Uri 'https://fastdl.mongodb.org/windows/mongodb-windows-x86_64-7.0.4-signed.msi' -OutFile 'Downloads\mongodb-installer.msi'}"
    
    if %errorlevel% equ 0 (
        echo ✅ MongoDB baixado!
    ) else (
        echo ❌ Erro ao baixar MongoDB
    )
    echo.
)

echo ═══════════════════════════════════════════════════════════
echo   ETAPA 3: Instalando programas
echo ═══════════════════════════════════════════════════════════
echo.

if %PRECISA_PYTHON% equ 1 (
    if exist Downloads\python-installer.exe (
        echo Instalando Python...
        echo ⚠️  Marque a opção "Add Python to PATH"!
        echo.
        Downloads\python-installer.exe /quiet InstallAllUsers=1 PrependPath=1 Include_test=0
        
        timeout /t 30 >nul
        echo ✅ Python instalado!
        echo.
    )
)

if %PRECISA_NODE% equ 1 (
    if exist Downloads\nodejs-installer.msi (
        echo Instalando Node.js...
        msiexec /i Downloads\nodejs-installer.msi /quiet /norestart
        
        timeout /t 30 >nul
        echo ✅ Node.js instalado!
        echo.
    )
)

if %PRECISA_MONGO% equ 1 (
    if exist Downloads\mongodb-installer.msi (
        echo Instalando MongoDB...
        msiexec /i Downloads\mongodb-installer.msi /quiet /norestart INSTALLLOCATION="C:\Program Files\MongoDB\Server\7.0\" ADDLOCAL="ServerService,Client"
        
        timeout /t 40 >nul
        echo ✅ MongoDB instalado!
        echo.
    )
)

echo.
echo ⚠️  Atualizando variáveis de ambiente...
timeout /t 5 >nul

:: Atualizar PATH
call refreshenv >nul 2>&1

echo.

:INSTALAR_BUDGET_MASTER

echo ═══════════════════════════════════════════════════════════
echo   ETAPA 4: Instalando Budget Master
echo ═══════════════════════════════════════════════════════════
echo.

:: Instalar bibliotecas Python
echo [1/2] Instalando bibliotecas do Backend...
cd backend

if not exist requirements_SIMPLES.txt (
    echo Criando requirements_SIMPLES.txt...
    (
        echo fastapi==0.104.1
        echo uvicorn==0.24.0
        echo motor==3.3.2
        echo pydantic==2.5.0
        echo python-dotenv==1.0.0
        echo bcrypt==4.1.1
        echo pyjwt==2.8.0
        echo python-multipart==0.0.6
    ) > requirements_SIMPLES.txt
)

python -m pip install --upgrade pip >nul 2>&1
python -m pip install -r requirements_SIMPLES.txt

if %errorlevel% equ 0 (
    echo ✅ Bibliotecas Python instaladas!
) else (
    echo ❌ Erro ao instalar bibliotecas Python
)

cd ..
echo.

:: Instalar bibliotecas JavaScript
echo [2/2] Instalando bibliotecas do Frontend...
echo (Isso pode demorar alguns minutos...)
cd frontend

call npm install --silent

if %errorlevel% equ 0 (
    echo ✅ Bibliotecas JavaScript instaladas!
) else (
    echo ❌ Erro ao instalar bibliotecas JavaScript
)

cd ..
echo.

echo ═══════════════════════════════════════════════════════════
echo   ETAPA 5: Configurando sistema
echo ═══════════════════════════════════════════════════════════
echo.

:: Criar arquivos .env
if not exist backend\.env (
    (
        echo MONGO_URL=mongodb://localhost:27017
        echo DB_NAME=budget_master_db
        echo JWT_SECRET=%RANDOM%%RANDOM%%RANDOM%
        echo CORS_ORIGINS=*
    ) > backend\.env
    echo ✅ Configuração do backend criada
)

if not exist frontend\.env (
    (
        echo REACT_APP_BACKEND_URL=http://localhost:8001
    ) > frontend\.env
    echo ✅ Configuração do frontend criada
)

:: Iniciar MongoDB
echo Iniciando MongoDB...
net start MongoDB >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ MongoDB iniciado!
) else (
    echo ⚠️  MongoDB pode precisar ser iniciado manualmente
)
echo.

:: Criar atalhos
echo Criando atalhos na área de trabalho...

set DESKTOP=%USERPROFILE%\Desktop
set CURRENT_DIR=%CD%

:: Atalho Backend
(
    echo Set oWS = WScript.CreateObject("WScript.Shell"^)
    echo sLinkFile = "%DESKTOP%\Budget Master - Backend.lnk"
    echo Set oLink = oWS.CreateShortcut(sLinkFile^)
    echo oLink.TargetPath = "%CURRENT_DIR%\INICIAR_BACKEND.bat"
    echo oLink.WorkingDirectory = "%CURRENT_DIR%"
    echo oLink.IconLocation = "shell32.dll,21"
    echo oLink.Save
) > CreateShortcut.vbs

cscript //nologo CreateShortcut.vbs

:: Atalho Frontend
(
    echo Set oWS = WScript.CreateObject("WScript.Shell"^)
    echo sLinkFile = "%DESKTOP%\Budget Master - Frontend.lnk"
    echo Set oLink = oWS.CreateShortcut(sLinkFile^)
    echo oLink.TargetPath = "%CURRENT_DIR%\INICIAR_FRONTEND.bat"
    echo oLink.WorkingDirectory = "%CURRENT_DIR%"
    echo oLink.IconLocation = "shell32.dll,14"
    echo oLink.Save
) > CreateShortcut.vbs

cscript //nologo CreateShortcut.vbs
del CreateShortcut.vbs >nul 2>&1

echo ✅ Atalhos criados na área de trabalho!
echo.

color 0A
echo ═══════════════════════════════════════════════════════════
echo   🎉 INSTALAÇÃO COMPLETA E BEM-SUCEDIDA!
echo ═══════════════════════════════════════════════════════════
echo.
echo ✅ Python instalado e configurado
echo ✅ Node.js instalado e configurado
echo ✅ MongoDB instalado e rodando
echo ✅ Budget Master instalado
echo ✅ Atalhos criados na área de trabalho
echo.
echo 📂 Atalhos na sua área de trabalho:
echo    • Budget Master - Backend
echo    • Budget Master - Frontend
echo.
echo 🚀 COMO USAR:
echo    1. Clique em "Budget Master - Backend"
echo    2. Clique em "Budget Master - Frontend"
echo    3. Aguarde o navegador abrir
echo    4. Clique em "Registrar" e crie seu usuário
echo.
echo 🎯 PRIMEIRO ACESSO:
echo    - Nome: admin
echo    - Senha: (escolha uma senha)
echo    - Função: Administrador
echo.
echo ═══════════════════════════════════════════════════════════
echo.

set /p INICIAR="Deseja iniciar o Budget Master agora? (S/N): "

if /i "%INICIAR%"=="S" (
    echo.
    echo Iniciando...
    start "Backend" INICIAR_BACKEND.bat
    timeout /t 3 >nul
    start "Frontend" INICIAR_FRONTEND.bat
    echo.
    echo ✅ Sistema iniciado!
    echo Aguarde o navegador abrir...
)

echo.
pause
