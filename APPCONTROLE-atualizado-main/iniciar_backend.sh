#!/bin/bash

echo "========================================"
echo "  INICIANDO BACKEND - Budget Master"
echo "========================================"
echo ""
echo "Backend rodando em: http://localhost:8001"
echo ""
echo "Para parar, pressione Ctrl + C"
echo ""

cd backend
python3 -m uvicorn server:app --host 0.0.0.0 --port 8001 --reload
