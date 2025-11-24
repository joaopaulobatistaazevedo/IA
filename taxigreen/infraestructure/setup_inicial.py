import os
import json
from taxigreen.config.config import DATA_DIR, GRAPH_FILE, VEHICLES_FILE, PATH_FILE, METRICS_FILE


def setup():
    """Configura o sistema pela primeira vez"""
    
    print("\n=== Setup Inicial ===")
    
    # Verificar se já existe
    if os.path.exists(GRAPH_FILE) and os.path.exists(VEHICLES_FILE):
        resposta = input("Setup já foi feito. Deseja refazer? (s/N): ")
        if resposta.lower() != 's':
            print("Setup cancelado.")
            return
    
    # Criar diretório data
    os.makedirs(DATA_DIR, exist_ok=True)
    print(f"✓ Diretório criado: {DATA_DIR}")
    
    # ==== GRAFO EXPANDIDO DA CIDADE DE BRAGA ====
    nodes = [
        # ZONA CENTRO HISTÓRICO
        {"id": 1, "lat": 41.5505, "lon": -8.4266, "name": "Sé de Braga", "charger": False, "fuel": False},
        {"id": 2, "lat": 41.5454, "lon": -8.4260, "name": "Praça da República", "charger": False, "fuel": False},
        {"id": 3, "lat": 41.5510, "lon": -8.4310, "name": "Arco da Porta Nova", "charger": False, "fuel": False},
        {"id": 4, "lat": 41.5475, "lon": -8.4220, "name": "Avenida Central", "charger": False, "fuel": False},
        
        # ZONA HOSPITALAR E SERVIÇOS
        {"id": 5, "lat": 41.5495, "lon": -8.4198, "name": "Hospital de Braga", "charger": False, "fuel": False},
        {"id": 6, "lat": 41.5520, "lon": -8.4150, "name": "Centro Saúde", "charger": False, "fuel": False},
        
        # ZONA UNIVERSITÁRIA
        {"id": 7, "lat": 41.5607, "lon": -8.3989, "name": "Universidade do Minho", "charger": False, "fuel": False},
        {"id": 8, "lat": 41.5650, "lon": -8.4050, "name": "Campus de Gualtar", "charger": False, "fuel": False},
        {"id": 9, "lat": 41.5580, "lon": -8.4020, "name": "Residências UM", "charger": False, "fuel": False},
        
        # ZONA COMERCIAL
        {"id": 10, "lat": 41.5539, "lon": -8.4085, "name": "BragaParque", "charger": False, "fuel": False},
        {"id": 11, "lat": 41.5380, "lon": -8.4140, "name": "Retail Park", "charger": False, "fuel": False},
        {"id": 12, "lat": 41.5420, "lon": -8.4180, "name": "Minho Center", "charger": False, "fuel": False},
        
        # ZONA RESIDENCIAL NORTE
        {"id": 13, "lat": 41.5680, "lon": -8.4120, "name": "Fujacal", "charger": False, "fuel": False},
        {"id": 14, "lat": 41.5620, "lon": -8.4180, "name": "Nogueira", "charger": False, "fuel": False},
        {"id": 15, "lat": 41.5590, "lon": -8.4250, "name": "São Lázaro", "charger": False, "fuel": False},
        
        # ZONA RESIDENCIAL SUL
        {"id": 16, "lat": 41.5350, "lon": -8.4200, "name": "Maximinos", "charger": False, "fuel": False},
        {"id": 17, "lat": 41.5320, "lon": -8.4250, "name": "Espinho", "charger": False, "fuel": False},
        {"id": 18, "lat": 41.5390, "lon": -8.4320, "name": "Cabreiros", "charger": False, "fuel": False},
        
        # ZONA RESIDENCIAL LESTE
        {"id": 19, "lat": 41.5480, "lon": -8.4050, "name": "São Victor", "charger": False, "fuel": False},
        {"id": 20, "lat": 41.5450, "lon": -8.4100, "name": "Lamaçães", "charger": False, "fuel": False},
        
        # ZONA RESIDENCIAL OESTE
        {"id": 21, "lat": 41.5550, "lon": -8.4350, "name": "Real", "charger": False, "fuel": False},
        {"id": 22, "lat": 41.5520, "lon": -8.4400, "name": "Ferreiros", "charger": False, "fuel": False},
        {"id": 23, "lat": 41.5480, "lon": -8.4380, "name": "Celeiros", "charger": False, "fuel": False},
        
        # EIXOS PRINCIPAIS
        {"id": 24, "lat": 41.5560, "lon": -8.4200, "name": "Rotunda UM", "charger": False, "fuel": False},
        {"id": 25, "lat": 41.5430, "lon": -8.4280, "name": "Rotunda Minho Center", "charger": False, "fuel": False},
        
        # ESTAÇÕES DE RECARGA (integradas no grafo)
        {"id": 26, "lat": 41.5613, "lon": -8.3965, "name": "Posto Mobilidade - UM", "charger": True, "fuel": False},
        {"id": 27, "lat": 41.5608, "lon": -8.4012, "name": "Estação EV Braga Parque", "charger": True, "fuel": False},
        {"id": 28, "lat": 41.5498, "lon": -8.4079, "name": "Carregador Altice Forum", "charger": True, "fuel": False},
        {"id": 29, "lat": 41.5420, "lon": -8.4320, "name": "Recarga Minho Center", "charger": True, "fuel": False},
        
        # POSTOS DE COMBUSTÍVEL (integrados no grafo)
        {"id": 30, "lat": 41.5547, "lon": -8.4060, "name": "Galp - Lamaçães", "charger": False, "fuel": True},
        {"id": 31, "lat": 41.5584, "lon": -8.4354, "name": "BP - Celeiros", "charger": False, "fuel": True},
        {"id": 32, "lat": 41.5767, "lon": -8.4074, "name": "Prio - Dume", "charger": False, "fuel": True},
        {"id": 33, "lat": 41.5370, "lon": -8.4180, "name": "Repsol - Sul", "charger": False, "fuel": True},
    ]
    
    edges = [
        # EIXO CENTRAL (Norte-Sul)
        {"from": 8, "to": 7, "distance": 0.8, "traffic": 1.0},
        {"from": 7, "to": 24, "distance": 0.6, "traffic": 1.0},
        {"from": 24, "to": 10, "distance": 0.5, "traffic": 1.1},
        {"from": 10, "to": 6, "distance": 0.8, "traffic": 1.0},
        {"from": 6, "to": 1, "distance": 0.5, "traffic": 1.1},
        {"from": 1, "to": 2, "distance": 0.6, "traffic": 1.2},
        {"from": 2, "to": 16, "distance": 1.2, "traffic": 1.0},
        {"from": 16, "to": 17, "distance": 0.7, "traffic": 1.0},
        
        # EIXO CENTRO HISTÓRICO
        {"from": 1, "to": 3, "distance": 0.5, "traffic": 1.3},
        {"from": 3, "to": 2, "distance": 0.7, "traffic": 1.2},
        {"from": 2, "to": 4, "distance": 0.5, "traffic": 1.1},
        {"from": 4, "to": 5, "distance": 0.6, "traffic": 1.0},
        
        # ZONA UNIVERSITÁRIA
        {"from": 7, "to": 9, "distance": 0.5, "traffic": 1.0},
        {"from": 9, "to": 8, "distance": 0.8, "traffic": 1.0},
        {"from": 7, "to": 26, "distance": 0.3, "traffic": 1.0},  # UM -> Posto EV
        {"from": 9, "to": 27, "distance": 0.6, "traffic": 1.0},  # Residências -> EV Braga
        
        # ZONA COMERCIAL
        {"from": 10, "to": 19, "distance": 0.7, "traffic": 1.0},
        {"from": 19, "to": 5, "distance": 0.5, "traffic": 1.0},
        {"from": 10, "to": 12, "distance": 0.9, "traffic": 1.1},
        {"from": 12, "to": 11, "distance": 0.6, "traffic": 1.0},
        {"from": 11, "to": 16, "distance": 0.5, "traffic": 1.0},
        
        # EIXO NORTE (Gualtar-Fujacal)
        {"from": 8, "to": 13, "distance": 0.6, "traffic": 1.0},
        {"from": 13, "to": 14, "distance": 0.8, "traffic": 1.0},
        {"from": 14, "to": 24, "distance": 0.5, "traffic": 1.0},
        {"from": 14, "to": 15, "distance": 0.8, "traffic": 1.0},
        
        # EIXO OESTE (Real-Ferreiros-Celeiros)
        {"from": 15, "to": 21, "distance": 0.9, "traffic": 1.0},
        {"from": 21, "to": 22, "distance": 0.8, "traffic": 1.0},
        {"from": 22, "to": 23, "distance": 0.5, "traffic": 1.0},
        {"from": 23, "to": 25, "distance": 0.7, "traffic": 1.0},
        {"from": 21, "to": 31, "distance": 0.4, "traffic": 1.0},  # Real -> BP
        
        # EIXO SUL (Maximinos-Espinho-Cabreiros)
        {"from": 16, "to": 11, "distance": 0.5, "traffic": 1.0},
        {"from": 17, "to": 18, "distance": 0.9, "traffic": 1.0},
        {"from": 18, "to": 25, "distance": 0.6, "traffic": 1.0},
        {"from": 16, "to": 33, "distance": 0.4, "traffic": 1.0},  # Maximinos -> Repsol
        
        # EIXO LESTE (São Victor-Lamaçães)
        {"from": 5, "to": 19, "distance": 0.5, "traffic": 1.0},
        {"from": 19, "to": 20, "distance": 0.6, "traffic": 1.0},
        {"from": 20, "to": 12, "distance": 0.7, "traffic": 1.0},
        {"from": 20, "to": 30, "distance": 0.3, "traffic": 1.0},  # Lamaçães -> Galp
        
        # ROTUNDAS E CONEXÕES PRINCIPAIS
        {"from": 24, "to": 15, "distance": 0.6, "traffic": 1.1},
        {"from": 24, "to": 14, "distance": 0.5, "traffic": 1.0},
        {"from": 25, "to": 12, "distance": 0.5, "traffic": 1.1},
        {"from": 25, "to": 18, "distance": 0.6, "traffic": 1.0},
        {"from": 25, "to": 23, "distance": 0.7, "traffic": 1.0},
        
        # CONEXÕES ESTAÇÕES DE RECARGA
        {"from": 10, "to": 27, "distance": 0.5, "traffic": 1.0},  # BragaParque -> EV Braga
        {"from": 27, "to": 24, "distance": 0.7, "traffic": 1.0},  # EV Braga -> Rotunda
        {"from": 19, "to": 28, "distance": 0.4, "traffic": 1.0},  # São Victor -> Altice
        {"from": 28, "to": 10, "distance": 0.6, "traffic": 1.0},  # Altice -> BragaParque
        {"from": 12, "to": 29, "distance": 0.3, "traffic": 1.0},  # Minho Center -> Recarga
        {"from": 29, "to": 25, "distance": 0.2, "traffic": 1.0},  # Recarga -> Rotunda
        
        # CONEXÕES POSTOS COMBUSTÍVEL
        {"from": 30, "to": 10, "distance": 0.6, "traffic": 1.0},  # Galp -> BragaParque
        {"from": 31, "to": 22, "distance": 0.5, "traffic": 1.0},  # BP -> Ferreiros
        {"from": 32, "to": 13, "distance": 1.2, "traffic": 1.0},  # Prio -> Fujacal
        {"from": 33, "to": 11, "distance": 0.5, "traffic": 1.0},  # Repsol -> Retail
        
        # CONEXÕES TRANSVERSAIS (melhor conectividade)
        {"from": 4, "to": 20, "distance": 0.8, "traffic": 1.0},
        {"from": 6, "to": 19, "distance": 0.7, "traffic": 1.0},
        {"from": 15, "to": 10, "distance": 0.9, "traffic": 1.1},
        {"from": 21, "to": 24, "distance": 1.0, "traffic": 1.1},
        {"from": 3, "to": 21, "distance": 1.1, "traffic": 1.2},
        {"from": 26, "to": 32, "distance": 1.5, "traffic": 1.0},  # Ligação estações norte
        {"from": 28, "to": 30, "distance": 0.7, "traffic": 1.0},  # Ligação recarga-combustível
    ]
    
    graph = {"nodes": nodes, "edges": edges}
    
    with open(GRAPH_FILE, 'w', encoding='utf-8') as f:
        json.dump(graph, f, indent=2, ensure_ascii=False)
    
    # Contadores
    chargers = sum(1 for n in nodes if n['charger'])
    fuel_stations = sum(1 for n in nodes if n['fuel'])
    regular_nodes = len(nodes) - chargers - fuel_stations
    
    print(f"Grafo criado:")
    print(f" {len(nodes)} nós totais")
    print(f" {regular_nodes} pontos de interesse")
    print(f" {chargers} estações de recarga")
    print(f" {fuel_stations} postos de combustível")
    print(f" {len(edges)} arestas")
    
    # ==== FROTA INICIAL (veículos em nodos específicos) ====
    vehicles = [
        # Táxis Elétricos
        {"id": "EV01", "type": "EV", "lat": 41.5505, "lon": -8.4266, "battery": 85.0, "state": "idle", "capacity": 4, "current_node": 1},  # Sé
        {"id": "EV02", "type": "EV", "lat": 41.5607, "lon": -8.3989, "battery": 70.0, "state": "idle", "capacity": 4, "current_node": 7},  # UM
        {"id": "EV03", "type": "EV", "lat": 41.5539, "lon": -8.4085, "battery": 45.0, "state": "idle", "capacity": 4, "current_node": 10}, # BragaParque
        {"id": "EV04", "type": "EV", "lat": 41.5454, "lon": -8.4260, "battery": 60.0, "state": "idle", "capacity": 4, "current_node": 2},  # Praça República
        
        # Táxis Combustão
        {"id": "ICE01", "type": "ICE", "lat": 41.5495, "lon": -8.4198, "battery": 100.0, "state": "idle", "capacity": 4, "current_node": 5}, # Hospital
        {"id": "ICE02", "type": "ICE", "lat": 41.5380, "lon": -8.4140, "battery": 75.0, "state": "idle", "capacity": 4, "current_node": 11}, # Retail Park
        {"id": "ICE03", "type": "ICE", "lat": 41.5550, "lon": -8.4350, "battery": 90.0, "state": "idle", "capacity": 4, "current_node": 21}, # Real
    ]
    
    with open(VEHICLES_FILE, 'w', encoding='utf-8') as f:
        json.dump(vehicles, f, indent=2, ensure_ascii=False)
    print(f"✓ Frota criada: {len(vehicles)} veículos")
    print(f"  • 4 Táxis Elétricos (EV01-EV04)")
    print(f"  • 3 Táxis Combustão (ICE01-ICE03)")
    
    # ==== FICHEIROS AUXILIARES ====
    with open(PATH_FILE, 'w', encoding='utf-8') as f:
        json.dump([], f)
    
    with open(METRICS_FILE, 'w', encoding='utf-8') as f:
        json.dump({}, f)
    
    print("✓ Ficheiros auxiliares criados")
    print("\n Setup completo! Sistema pronto a usar.")
    print(f"\n Rede com {len(nodes)} nós conectados por {len(edges)} arestas")
    print(" 7 veículos posicionados em nós estratégicos")
    print(" 4 estações de recarga integradas")
    print(" 4 postos de combustível integrados\n")