import threading
import os
import webbrowser
from http.server import SimpleHTTPRequestHandler, HTTPServer
import socket

class QuietHandler(SimpleHTTPRequestHandler):
    """Handler HTTP silencioso que suprime logs e erros do browser"""
    
    def log_message(self, format, *args):
        pass

    def handle(self):
        try:
            super().handle()
        except (BrokenPipeError, ConnectionResetError, socket.error):
            pass



def iniciar_servidor_http():
    """Inicia servidor HTTP para visualização"""
    # Mudar para o diretório taxigreen/ para servir tanto interface/ quanto data/
    interface_dir = os.path.dirname(__file__)
    taxigreen_dir = os.path.dirname(interface_dir)  # Um nível acima
    
    if not os.path.exists(taxigreen_dir):
        print(f" Diretório do projeto não encontrado: {taxigreen_dir}")
        return None

    os.chdir(taxigreen_dir)

    server = HTTPServer(("localhost", 8000), QuietHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()

    print(" Servidor HTTP em execução: http://localhost:8000")
    return server


def abrir_mapa():
    """Inicia o servidor e abre o mapa no navegador"""
    server = iniciar_servidor_http()
    if server:
        webbrowser.open("http://localhost:8000/interface/index.html")
