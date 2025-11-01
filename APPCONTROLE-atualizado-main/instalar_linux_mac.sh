#!/bin/bash

echo "========================================"
echo "  INSTALACAO AUTOMATICA - Budget Master"
echo "========================================"
echo ""

echo "[1/4] Verificando Python..."
if ! command -v python3 &> /dev/null; then
    echo "ERRO: Python3 nao encontrado!"
    echo "Ubuntu/Debian: sudo apt install python3 python3-pip"
    echo "Mac: brew install python3"
    exit 1
fi
echo "OK!"
echo ""

echo "[2/4] Instalando bibliotecas do Backend..."
cd backend
pip3 install -r requirements_SIMPLES.txt
if [ $? -ne 0 ]; then
    echo "ERRO ao instalar bibliotecas Python!"
    exit 1
fi
echo "OK!"
echo ""

echo "[3/4] Verificando Node.js..."
cd ..
if ! command -v node &> /dev/null; then
    echo "ERRO: Node.js nao encontrado!"
    echo "Ubuntu/Debian: sudo apt install nodejs npm"
    echo "Mac: brew install node"
    exit 1
fi
echo "OK!"
echo ""

echo "[4/4] Instalando bibliotecas do Frontend..."
cd frontend
npm install
if [ $? -ne 0 ]; then
    echo "ERRO ao instalar bibliotecas JavaScript!"
    exit 1
fi
echo "OK!"
echo ""

cd ..
echo "========================================"
echo "  INSTALACAO CONCLUIDA COM SUCESSO!"
echo "========================================"
echo ""
echo "Para iniciar o sistema, execute:"
echo "  1. ./iniciar_backend.sh"
echo "  2. ./iniciar_frontend.sh"
echo ""
echo "Dando permissoes de execucao..."
chmod +x iniciar_backend.sh
chmod +x iniciar_frontend.sh
echo "Pronto!"
