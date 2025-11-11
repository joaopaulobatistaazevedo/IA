
import threading
import sys
import os

# Adicionar paths necessários
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(BASE_DIR, 'models'))
sys.path.insert(0, os.path.join(BASE_DIR, 'interface'))


from http.server import SimpleHTTPRequestHandler, HTTPServer


class QuietHandler(SimpleHTTPRequestHandler):
    """Handler HTTP silencioso (sem spam no terminal)"""
    def log_message(self, format, *args):
        pass


def iniciar_servidor_http():
    """Inicia servidor HTTP para visualização"""
    interface_dir = os.path.dirname(__file__)
    os.chdir(interface_dir)
    
    server = HTTPServer(("localhost", 8000), QuietHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    print("✓ Servidor HTTP: http://localhost:8000")
