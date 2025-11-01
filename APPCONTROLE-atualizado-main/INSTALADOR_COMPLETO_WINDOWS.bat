@echo off
chcp 65001 >nul
color 0A
title Instalador Completo - Budget Master

echo.
echo ╔═══════════════════════════════════════════════════════════╗
echo ║                                                           ║
echo ║        💰 INSTALADOR COMPLETO - BUDGET MASTER            ║
echo ║              Sistema de Controle Financeiro               ║
echo ║                                                           ║
echo ╚═══════════════════════════════════════════════════════════╝
echo.
echo.

:: Verificar se está rodando como Administrador
net session >nul 2>&1
if %errorLevel% neq 0 (
    echo ⚠️  ATENÇÃO: Execute como ADMINISTRADOR!
    echo.
    echo Clique com botão direito neste arquivo e escolha:
    echo "Executar como administrador"
    echo.
    pause
    exit
)

echo ✅ Rodando como Administrador...
echo.
echo ═══════════════════════════════════════════════════════════
echo   ETAPA 1: Verificando programas necessários
echo ═══════════════════════════════════════════════════════════
echo.

set PYTHON_OK=0
set NODE_OK=0
set MONGO_OK=0
set PRECISA_INSTALAR=0

:: Verificar Python
echo [1/3] Verificando Python...
python --version >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ Python está instalado!
    python --version
    set PYTHON_OK=1
) else (
    echo ❌ Python NÃO está instalado
    set PRECISA_INSTALAR=1
)
echo.

:: Verificar Node.js
echo [2/3] Verificando Node.js...
node --version >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ Node.js está instalado!
    node --version
    set NODE_OK=1
) else (
    echo ❌ Node.js NÃO está instalado
    set PRECISA_INSTALAR=1
)
echo.

:: Verificar MongoDB
echo [3/3] Verificando MongoDB...
sc query MongoDB >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ MongoDB está instalado!
    set MONGO_OK=1
) else (
    echo ❌ MongoDB NÃO está instalado
    set PRECISA_INSTALAR=1
)
echo.

:: Se precisar instalar algo
if %PRECISA_INSTALAR% equ 1 (
    echo ═══════════════════════════════════════════════════════════
    echo   ⚠️  PROGRAMAS FALTANDO - VAMOS INSTALAR!
    echo ═══════════════════════════════════════════════════════════
    echo.
    echo Vou abrir os sites de download para você instalar:
    echo.
    
    if %PYTHON_OK% equ 0 (
        echo 🐍 Python - https://www.python.org/downloads/
        echo    ⚠️  IMPORTANTE: Marque "Add Python to PATH"!
        echo.
    )
    
    if %NODE_OK% equ 0 (
        echo 🟢 Node.js - https://nodejs.org/
        echo    Baixe a versão LTS (recomendada)
        echo.
    )
    
    if %MONGO_OK% equ 0 (
        echo 🍃 MongoDB - https://www.mongodb.com/try/download/community
        echo    Baixe a versão Community
        echo.
    )
    
    echo ═══════════════════════════════════════════════════════════
    echo.
    set /p ABRIR="Deseja que eu abra os sites agora? (S/N): "
    
    if /i "%ABRIR%"=="S" (
        if %PYTHON_OK% equ 0 (
            start https://www.python.org/downloads/
            timeout /t 2 >nul
        )
        if %NODE_OK% equ 0 (
            start https://nodejs.org/
            timeout /t 2 >nul
        )
        if %MONGO_OK% equ 0 (
            start https://www.mongodb.com/try/download/community
        )
        
        echo.
        echo ═══════════════════════════════════════════════════════════
        echo   📥 INSTRUÇÕES DE INSTALAÇÃO:
        echo ═══════════════════════════════════════════════════════════
        echo.
        echo 1. Instale Python (MARQUE "Add Python to PATH"!)
        echo 2. Instale Node.js (use as configurações padrão)
        echo 3. Instale MongoDB (use as configurações padrão)
        echo 4. REINICIE O COMPUTADOR
        echo 5. Execute este instalador novamente
        echo.
        echo ⚠️  NÃO ESQUEÇA DE REINICIAR O COMPUTADOR!
        echo.
    ) else (
        echo.
        echo Instale manualmente:
        echo.
        echo 1. Python: https://www.python.org/downloads/
        echo    (Marque "Add Python to PATH")
        echo.
        echo 2. Node.js: https://nodejs.org/
        echo.
        echo 3. MongoDB: https://www.mongodb.com/try/download/community
        echo.
        echo 4. Depois, execute este instalador novamente
        echo.
    )
    
    pause
    exit
)

:: Todos os programas estão instalados
echo ═══════════════════════════════════════════════════════════
echo   ✅ TODOS OS PROGRAMAS ESTÃO INSTALADOS!
echo ═══════════════════════════════════════════════════════════
echo.
echo Vamos instalar as bibliotecas do Budget Master...
echo.
pause

echo ═══════════════════════════════════════════════════════════
echo   ETAPA 2: Instalando bibliotecas do Backend
echo ═══════════════════════════════════════════════════════════
echo.

cd backend
if exist requirements_SIMPLES.txt (
    echo Instalando bibliotecas Python...
    pip install --upgrade pip
    pip install -r requirements_SIMPLES.txt
    
    if %errorlevel% neq 0 (
        echo.
        echo ❌ Erro ao instalar bibliotecas Python!
        echo.
        echo Tente executar este comando manualmente:
        echo cd backend
        echo pip install -r requirements_SIMPLES.txt
        echo.
        pause
        exit
    )
    echo ✅ Bibliotecas Python instaladas com sucesso!
) else (
    echo ⚠️  Arquivo requirements_SIMPLES.txt não encontrado
    echo Criando arquivo...
    
    echo fastapi==0.104.1> requirements_SIMPLES.txt
    echo uvicorn==0.24.0>> requirements_SIMPLES.txt
    echo motor==3.3.2>> requirements_SIMPLES.txt
    echo pydantic==2.5.0>> requirements_SIMPLES.txt
    echo python-dotenv==1.0.0>> requirements_SIMPLES.txt
    echo bcrypt==4.1.1>> requirements_SIMPLES.txt
    echo pyjwt==2.8.0>> requirements_SIMPLES.txt
    echo python-multipart==0.0.6>> requirements_SIMPLES.txt
    
    pip install -r requirements_SIMPLES.txt
    echo ✅ Bibliotecas Python instaladas!
)

cd ..
echo.

echo ═══════════════════════════════════════════════════════════
echo   ETAPA 3: Instalando bibliotecas do Frontend
echo ═══════════════════════════════════════════════════════════
echo.

cd frontend
if exist package.json (
    echo Instalando bibliotecas JavaScript...
    echo (Isso pode demorar alguns minutos...)
    echo.
    
    call npm install
    
    if %errorlevel% neq 0 (
        echo.
        echo ❌ Erro ao instalar bibliotecas JavaScript!
        echo.
        echo Tente executar este comando manualmente:
        echo cd frontend
        echo npm install
        echo.
        pause
        exit
    )
    echo ✅ Bibliotecas JavaScript instaladas com sucesso!
) else (
    echo ❌ Arquivo package.json não encontrado!
    echo Verifique se você está na pasta correta.
    pause
    exit
)

cd ..
echo.

echo ═══════════════════════════════════════════════════════════
echo   ETAPA 4: Verificando MongoDB
echo ═══════════════════════════════════════════════════════════
echo.

echo Iniciando serviço MongoDB...
net start MongoDB >nul 2>&1

sc query MongoDB | find "RUNNING" >nul
if %errorlevel% equ 0 (
    echo ✅ MongoDB está rodando!
) else (
    echo ⚠️  MongoDB não está rodando
    echo Tentando iniciar...
    net start MongoDB
    
    if %errorlevel% neq 0 (
        echo ❌ Não foi possível iniciar MongoDB
        echo Execute manualmente: Serviços → MongoDB → Iniciar
    )
)
echo.

echo ═══════════════════════════════════════════════════════════
echo   ETAPA 5: Criando atalhos na área de trabalho
echo ═══════════════════════════════════════════════════════════
echo.

set DESKTOP=%USERPROFILE%\Desktop
set CURRENT_DIR=%CD%

:: Criar atalho para Backend
echo Set oWS = WScript.CreateObject("WScript.Shell") > CreateShortcut.vbs
echo sLinkFile = "%DESKTOP%\Budget Master - Backend.lnk" >> CreateShortcut.vbs
echo Set oLink = oWS.CreateShortcut(sLinkFile) >> CreateShortcut.vbs
echo oLink.TargetPath = "%CURRENT_DIR%\INICIAR_BACKEND.bat" >> CreateShortcut.vbs
echo oLink.WorkingDirectory = "%CURRENT_DIR%" >> CreateShortcut.vbs
echo oLink.Description = "Iniciar Backend do Budget Master" >> CreateShortcut.vbs
echo oLink.IconLocation = "shell32.dll,21" >> CreateShortcut.vbs
echo oLink.Save >> CreateShortcut.vbs

cscript CreateShortcut.vbs >nul
echo ✅ Atalho criado: Budget Master - Backend

:: Criar atalho para Frontend
echo Set oWS = WScript.CreateObject("WScript.Shell") > CreateShortcut.vbs
echo sLinkFile = "%DESKTOP%\Budget Master - Frontend.lnk" >> CreateShortcut.vbs
echo Set oLink = oWS.CreateShortcut(sLinkFile) >> CreateShortcut.vbs
echo oLink.TargetPath = "%CURRENT_DIR%\INICIAR_FRONTEND.bat" >> CreateShortcut.vbs
echo oLink.WorkingDirectory = "%CURRENT_DIR%" >> CreateShortcut.vbs
echo oLink.Description = "Iniciar Frontend do Budget Master" >> CreateShortcut.vbs
echo oLink.IconLocation = "shell32.dll,14" >> CreateShortcut.vbs
echo oLink.Save >> CreateShortcut.vbs

cscript CreateShortcut.vbs >nul
echo ✅ Atalho criado: Budget Master - Frontend

:: Criar atalho para Documentação
echo Set oWS = WScript.CreateObject("WScript.Shell") > CreateShortcut.vbs
echo sLinkFile = "%DESKTOP%\Budget Master - Documentação.lnk" >> CreateShortcut.vbs
echo Set oLink = oWS.CreateShortcut(sLinkFile) >> CreateShortcut.vbs
echo oLink.TargetPath = "%CURRENT_DIR%\LEIA_PRIMEIRO.txt" >> CreateShortcut.vbs
echo oLink.WorkingDirectory = "%CURRENT_DIR%" >> CreateShortcut.vbs
echo oLink.Description = "Documentação do Budget Master" >> CreateShortcut.vbs
echo oLink.IconLocation = "shell32.dll,70" >> CreateShortcut.vbs
echo oLink.Save >> CreateShortcut.vbs

cscript CreateShortcut.vbs >nul
echo ✅ Atalho criado: Budget Master - Documentação

del CreateShortcut.vbs >nul 2>&1
echo.

echo ═══════════════════════════════════════════════════════════
echo   ETAPA 6: Configurando arquivos .env
echo ═══════════════════════════════════════════════════════════
echo.

:: Verificar e criar .env do backend se não existir
if not exist backend\.env (
    echo Criando backend\.env...
    echo MONGO_URL=mongodb://localhost:27017> backend\.env
    echo DB_NAME=budget_master_db>> backend\.env
    echo JWT_SECRET=%RANDOM%%RANDOM%%RANDOM%>> backend\.env
    echo CORS_ORIGINS=*>> backend\.env
    echo ✅ Arquivo backend\.env criado
) else (
    echo ✅ Arquivo backend\.env já existe
)

:: Verificar e criar .env do frontend se não existir
if not exist frontend\.env (
    echo Criando frontend\.env...
    echo REACT_APP_BACKEND_URL=http://localhost:8001> frontend\.env
    echo ✅ Arquivo frontend\.env criado
) else (
    echo ✅ Arquivo frontend\.env já existe
)
echo.

echo ═══════════════════════════════════════════════════════════
echo   ✅ INSTALAÇÃO CONCLUÍDA COM SUCESSO!
echo ═══════════════════════════════════════════════════════════
echo.
echo 🎉 O Budget Master está pronto para usar!
echo.
echo 📂 Atalhos criados na sua área de trabalho:
echo    • Budget Master - Backend
echo    • Budget Master - Frontend
echo    • Budget Master - Documentação
echo.
echo 🚀 COMO USAR:
echo    1. Clique no atalho "Budget Master - Backend"
echo    2. Clique no atalho "Budget Master - Frontend"
echo    3. O navegador abrirá automaticamente!
echo.
echo 📖 Para mais informações, veja a Documentação
echo.
echo ⚠️  IMPORTANTE: 
echo    - Execute sempre o Backend PRIMEIRO
echo    - Depois execute o Frontend
echo    - Não feche as janelas enquanto estiver usando
echo.
echo 🔐 PRIMEIRO ACESSO:
echo    - Clique em "Registrar"
echo    - Crie um usuário Administrador
echo    - Faça login e comece a usar!
echo.
echo ═══════════════════════════════════════════════════════════
echo.

:: Perguntar se quer iniciar agora
set /p INICIAR="Deseja iniciar o Budget Master agora? (S/N): "

if /i "%INICIAR%"=="S" (
    echo.
    echo Iniciando Budget Master...
    echo.
    start "Budget Master - Backend" INICIAR_BACKEND.bat
    timeout /t 3 >nul
    start "Budget Master - Frontend" INICIAR_FRONTEND.bat
    echo.
    echo ✅ Sistema iniciado!
    echo Aguarde o navegador abrir...
    echo.
)

pause
