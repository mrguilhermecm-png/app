@echo off
chcp 65001 >nul
color 0B
title Baixar Programas Necessários - Budget Master

echo.
echo ╔═══════════════════════════════════════════════════════════╗
echo ║                                                           ║
echo ║     📥 BAIXAR PROGRAMAS NECESSÁRIOS - BUDGET MASTER      ║
echo ║                                                           ║
echo ╚═══════════════════════════════════════════════════════════╝
echo.
echo.
echo Este script vai baixar os instaladores necessários para você.
echo.
echo ═══════════════════════════════════════════════════════════
echo   Programas que serão baixados:
echo ═══════════════════════════════════════════════════════════
echo.
echo 🐍 Python 3.12 (mais recente)
echo 🟢 Node.js 20 LTS (recomendado)
echo 🍃 MongoDB 7.0 Community
echo.
echo Total aproximado: ~500 MB
echo.
pause

:: Criar pasta Downloads se não existir
if not exist "Downloads" mkdir Downloads

echo.
echo ═══════════════════════════════════════════════════════════
echo   Baixando instaladores...
echo ═══════════════════════════════════════════════════════════
echo.

:: Baixar Python
echo [1/3] Baixando Python...
echo URL: https://www.python.org/ftp/python/3.12.0/python-3.12.0-amd64.exe
echo.
powershell -Command "& {[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12; Invoke-WebRequest -Uri 'https://www.python.org/ftp/python/3.12.0/python-3.12.0-amd64.exe' -OutFile 'Downloads\python-installer.exe'}"

if %errorlevel% equ 0 (
    echo ✅ Python baixado com sucesso!
) else (
    echo ❌ Erro ao baixar Python
    echo Baixe manualmente: https://www.python.org/downloads/
)
echo.

:: Baixar Node.js
echo [2/3] Baixando Node.js...
echo URL: https://nodejs.org/dist/v20.10.0/node-v20.10.0-x64.msi
echo.
powershell -Command "& {[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12; Invoke-WebRequest -Uri 'https://nodejs.org/dist/v20.10.0/node-v20.10.0-x64.msi' -OutFile 'Downloads\nodejs-installer.msi'}"

if %errorlevel% equ 0 (
    echo ✅ Node.js baixado com sucesso!
) else (
    echo ❌ Erro ao baixar Node.js
    echo Baixe manualmente: https://nodejs.org/
)
echo.

:: Baixar MongoDB
echo [3/3] Baixando MongoDB...
echo URL: https://fastdl.mongodb.org/windows/mongodb-windows-x86_64-7.0.4-signed.msi
echo.
powershell -Command "& {[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12; Invoke-WebRequest -Uri 'https://fastdl.mongodb.org/windows/mongodb-windows-x86_64-7.0.4-signed.msi' -OutFile 'Downloads\mongodb-installer.msi'}"

if %errorlevel% equ 0 (
    echo ✅ MongoDB baixado com sucesso!
) else (
    echo ❌ Erro ao baixar MongoDB
    echo Baixe manualmente: https://www.mongodb.com/try/download/community
)
echo.

echo ═══════════════════════════════════════════════════════════
echo   ✅ DOWNLOAD CONCLUÍDO!
echo ═══════════════════════════════════════════════════════════
echo.
echo Os instaladores estão na pasta: Downloads\
echo.
echo 📋 PRÓXIMOS PASSOS:
echo.
echo 1. Instale Python (Downloads\python-installer.exe)
echo    ⚠️  IMPORTANTE: Marque "Add Python to PATH"!
echo.
echo 2. Instale Node.js (Downloads\nodejs-installer.msi)
echo    Use as configurações padrão
echo.
echo 3. Instale MongoDB (Downloads\mongodb-installer.msi)
echo    Use as configurações padrão
echo.
echo 4. REINICIE O COMPUTADOR
echo.
echo 5. Execute: INSTALADOR_COMPLETO_WINDOWS.bat
echo.
echo ═══════════════════════════════════════════════════════════
echo.

set /p INSTALAR="Deseja que eu abra os instaladores agora? (S/N): "

if /i "%INSTALAR%"=="S" (
    echo.
    echo Abrindo instaladores...
    echo.
    echo ⚠️  LEMBRE-SE: Ao instalar Python, marque "Add Python to PATH"!
    echo.
    timeout /t 3
    
    if exist Downloads\python-installer.exe (
        echo Iniciando instalação do Python...
        start /wait Downloads\python-installer.exe
    )
    
    if exist Downloads\nodejs-installer.msi (
        echo Iniciando instalação do Node.js...
        start /wait msiexec /i Downloads\nodejs-installer.msi
    )
    
    if exist Downloads\mongodb-installer.msi (
        echo Iniciando instalação do MongoDB...
        start /wait msiexec /i Downloads\mongodb-installer.msi
    )
    
    echo.
    echo ═══════════════════════════════════════════════════════════
    echo   INSTALAÇÕES CONCLUÍDAS!
    echo ═══════════════════════════════════════════════════════════
    echo.
    echo ⚠️  AGORA VOCÊ PRECISA REINICIAR O COMPUTADOR!
    echo.
    echo Depois de reiniciar, execute:
    echo INSTALADOR_COMPLETO_WINDOWS.bat
    echo.
    
    set /p REINICIAR="Deseja reiniciar o computador agora? (S/N): "
    
    if /i "%REINICIAR%"=="S" (
        echo.
        echo Reiniciando em 10 segundos...
        echo Pressione Ctrl+C para cancelar
        timeout /t 10
        shutdown /r /t 0
    )
)

echo.
pause
