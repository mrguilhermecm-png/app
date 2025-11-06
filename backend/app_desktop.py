"""
Budget Master - Aplicativo Desktop
Versão standalone que não precisa de instalação de Python, Node.js ou MongoDB
"""
import eel
import threading
import uvicorn
import sys
import os
from pathlib import Path

# Configura o diretório base
if getattr(sys, 'frozen', False):
    # Rodando como executável
    BASE_DIR = Path(sys._MEIPASS)
else:
    # Rodando como script Python
    BASE_DIR = Path(__file__).parent

# Configura o banco de dados SQLite
DB_FILE = Path.home() / 'BudgetMaster' / 'budget_master.db'
DB_FILE.parent.mkdir(parents=True, exist_ok=True)

# Atualiza as variáveis de ambiente
os.environ['DB_PATH'] = str(DB_FILE)

# Importa o servidor FastAPI
from server import app

def start_backend():
    """Inicia o servidor FastAPI em uma thread separada"""
    config = uvicorn.Config(
        app,
        host="127.0.0.1",
        port=8001,
        log_level="error",
        access_log=False
    )
    server = uvicorn.Server(config)
    server.run()

def start_app():
    """Inicia a aplicação desktop"""
    # Inicia o backend em uma thread
    backend_thread = threading.Thread(target=start_backend, daemon=True)
    backend_thread.start()
    
    # Aguarda o backend iniciar
    import time
    time.sleep(2)
    
    # Configura Eel para servir o frontend
    frontend_path = BASE_DIR.parent / 'frontend' / 'build'
    
    # Inicia Eel
    eel.init(str(frontend_path))
    
    try:
        # Abre a janela do navegador embutido
        eel.start(
            'index.html',
            mode='edge',  # Usa Edge/Chrome
            size=(1400, 900),
            port=8000,
            block=True,
            close_callback=lambda *args: None
        )
    except (SystemExit, MemoryError, KeyboardInterrupt):
        pass

if __name__ == '__main__':
    start_app()
