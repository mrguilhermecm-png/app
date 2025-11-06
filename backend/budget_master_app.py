"""
Budget Master - Executável Standalone
Aplicativo completo em um único arquivo executável
Não precisa instalar Python, Node.js ou MongoDB!
"""

import os
import sys
import webbrowser
import threading
import time
from pathlib import Path

# Configuração de diretórios
if getattr(sys, 'frozen', False):
    BASE_DIR = Path(sys._MEIPASS)
    DATA_DIR = Path.home() / 'BudgetMaster'
else:
    BASE_DIR = Path(__file__).parent
    DATA_DIR = BASE_DIR

# Cria diretório de dados
DATA_DIR.mkdir(parents=True, exist_ok=True)

# Configura banco de dados
DB_PATH = DATA_DIR / 'budget_master.db'
os.environ['DB_PATH'] = str(DB_PATH)

# Importa FastAPI e servidor
import uvicorn
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from starlette.middleware.cors import CORSMiddleware

# Importa o app FastAPI do server.py
from server import api_router, app as fastapi_app

# Configura o servidor para servir também o frontend
frontend_build = BASE_DIR.parent / 'frontend' / 'build'

# Monta a pasta de arquivos estáticos DEPOIS das rotas da API
if frontend_build.exists():
    # Serve arquivos estáticos (CSS, JS, imagens)
    fastapi_app.mount("/static", StaticFiles(directory=str(frontend_build / "static")), name="static")
    fastapi_app.mount("/", StaticFiles(directory=str(frontend_build), html=True), name="frontend")

def open_browser():
    """Abre o navegador após 2 segundos"""
    time.sleep(2)
    webbrowser.open('http://127.0.0.1:8001')

def main():
    """Função principal"""
    print("=" * 60)
    print("  💰 BUDGET MASTER v2.0 - Sistema de Controle Financeiro")
    print("=" * 60)
    print()
    print("  🗄️  Banco de dados:", DB_PATH)
    print("  🌐 Abrindo navegador em: http://127.0.0.1:8001")
    print()
    print("  ⚠️  NÃO FECHE ESTA JANELA!")
    print("  💡 Para sair, feche o navegador e pressione Ctrl+C aqui")
    print()
    print("=" * 60)
    print()
    
    # Abre o navegador em uma thread separada
    browser_thread = threading.Thread(target=open_browser, daemon=True)
    browser_thread.start()
    
    # Inicia o servidor
    try:
        uvicorn.run(
            fastapi_app,
            host="127.0.0.1",
            port=8001,
            log_level="error",
            access_log=False
        )
    except KeyboardInterrupt:
        print("\n\n✅ Budget Master fechado com sucesso!")
        sys.exit(0)

if __name__ == '__main__':
    main()
