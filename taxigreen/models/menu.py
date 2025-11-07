
import sys
import os
import json
import webbrowser

from setup_inicial import setup_inicial
import threading
from http.server import SimpleHTTPRequestHandler, HTTPServer

class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass  # Desativa o spam no terminal

def iniciar_servidor():
    os.chdir(os.path.join(os.path.dirname(__file__), "..", "interface"))
    server = HTTPServer(("localhost", 8000), QuietHandler)  # Usar handler silencioso
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    print("Servidor HTTP em http://localhost:8000 (a correr em segundo plano)")


# Adiciona o caminho da pasta interface
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'interface'))


try:
    from interface.simulate import simulate_movements
except Exception:
    try:
        # Import relativo (quando package é usado de forma diferente)
        from ..interface.simulate import simulate_movements
    except Exception:
        simulate_movements = None

def menu():
    while True:
        print("\n=== MENU PRINCIPAL ===")
        print("1. Setup do programa")
        print("2. Simular viagens")
        print("3. Mostrar mapa")
        print("4. Adicionar veículo")
        print("5. Mostrar lista de veículos")
        print("6. Sair")

        escolha = input("Escolha: ")

        if escolha == "1":
            setup_inicial() #Esta a funcionar
        elif escolha == "2":
            steps = int(input("Número de movimentos: "))
            simulate_movements(steps) #Esta javardado e nao esta a funcionar
        elif escolha == "3":
            mostrar_mapa() #Esta a funcionar
        elif escolha == "4":
            adicionar_veiculo_json() #Esta a funcionar
        elif escolha == "5":
            mostrar_veiculos() #Esta a funcionar
        elif escolha == "6":
            break







#FUNÇÕES AUXILIARES

def mostrar_mapa():
    iniciar_servidor()
    webbrowser.open("http://localhost:8000/index.html")
    input("\nMapa aberto no navegador. Pressione ENTER para voltar ao menu...")


def mostrar_veiculos():
    vehicles = load_vehicles()

    if not vehicles:
        print("\n  Não há veículos registados.\n")
        return

    print("\n=== 🚕 Veículos registados ===\n")

    for v in vehicles:
        print(f"ID:        {v.get('id')}")
        print(f"Tipo:      {v.get('type')}")
        print(f"Latitude:  {v.get('lat')}")
        print(f"Longitude: {v.get('lon')}")
        print(f"Estado:    {v.get('state')}")
        
        if v.get("type") == "EV":
            print(f"Bateria:   {v.get('battery')}%")

        print("------------------------------")

    print()




BASE_DIR = os.path.dirname(os.path.abspath(__file__))
VEH_FILE = os.path.join(BASE_DIR, "..", "interface", "data", "vehicles.json")
VEH_FILE = os.path.normpath(VEH_FILE)

def load_vehicles():
    """Carrega a lista de veículos do JSON"""
    if not os.path.exists(VEH_FILE):
        return []
    with open(VEH_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)

def save_vehicles(vehicles):
    os.makedirs(os.path.dirname(VEH_FILE), exist_ok=True)
    with open(VEH_FILE, 'w', encoding='utf-8') as f:
        json.dump(vehicles, f, indent=2, ensure_ascii=False)

def adicionar_veiculo_json():
    """Adiciona um veículo novo ao vehicles.json"""
    vehicles = load_vehicles()
    
    # Pedir informações ao utilizador
    tipo = input("Tipo do veículo (EV ou ICE): ").upper()
    lat = float(input("Latitude inicial: "))
    lon = float(input("Longitude inicial: "))
    
    # Criar ID automático baseado no tipo e número sequencial
    count = sum(1 for v in vehicles if v['type'] == tipo)
    veh_id = f"{tipo}{count+1:02d}"  
    
    # Criar dicionário do veículo
    vehicle = {
        "id": veh_id,
        "type": tipo,
        "lat": lat,
        "lon": lon,
        "battery": 100 if tipo == "EV" else None,
        "state": "idle"
    }
    
    vehicles.append(vehicle)
    save_vehicles(vehicles)
    
    print(f"\n Veículo {veh_id} adicionado com sucesso!")
