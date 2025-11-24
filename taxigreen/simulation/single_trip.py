"""
Módulo para simular uma viagem única (ponto A para B)
"""
import json
from datetime import datetime
from typing import Optional, Tuple
from domain.request import RequestState


class SingleTripSimulator:
    
    def __init__(self, graph, nodes_dict):
        self.graph = graph
        self.nodes = nodes_dict
    
    def list_all_nodes(self, show_details: bool = True) -> list:
        nodes_list = sorted(self.nodes.items(), key=lambda x: x[0])
        
        if show_details:
            print("\n" + "="*80)
            print(" "*25 + "NOS DISPONIVEIS NO GRAFO")
            print("="*80)
            print(f"{'ID':<6} {'Nome':<40} {'Carregador':<12} {'Combustivel'}")
            print("-"*80)
            
            for node_id, node_data in nodes_list:
                name = node_data.get('name', f'Node {node_id}')
                charger = 'Sim' if node_data.get('charger', False) else 'Não'
                fuel = 'Sim' if node_data.get('fuel', False) else 'Não'
                print(f"{node_id:<6} {name:<40} {charger:<12} {fuel}")
            
            print("-"*80)
            print(f"Total: {len(nodes_list)} nós")
            print("="*80)
        
        return nodes_list
    
    def select_node_interactive(self, prompt: str = "Escolha um nó") -> Optional[int]:
        while True:
            print(f"\n{prompt}:")
            print("  - Digite o ID do nó diretamente")
            print("  - Digite 'lista' para ver todos os nós")
            print("  - Digite 'cancelar' para voltar")
            
            choice = input("\n> ").strip().lower()
            
            if choice == 'cancelar':
                return None
            
            elif choice == 'lista':
                self.list_all_nodes(show_details=True)
                continue
            
            else:
                try:
                    node_id = int(choice)
                    if node_id in self.nodes:
                        node_name = self.nodes[node_id].get('name', f'Node {node_id}')
                        print(f"Selecionado: {node_name} (ID: {node_id})")
                        return node_id
                    else:
                        print(f"Nó {node_id} não existe no grafo")
                except ValueError:
                    print("Entrada inválida. Use um número ou comando válido")
    
    def create_single_trip_request(self, origem: int, destino: int) -> RequestState:
        print("\n" + "-"*60)
        print("CONFIGURACAO DA VIAGEM")
        print("-"*60)
        
        try:
            passageiros = int(input("Número de passageiros (1-4) [1]: ").strip() or "1")
            passageiros = max(1, min(4, passageiros))
        except ValueError:
            passageiros = 1
        
        print("\nPrioridade:")
        print("  1. Normal")
        print("  2. Premium")
        print("  3. Urgent")
        prioridade_choice = input("Escolha (1-3) [1]: ").strip() or "1"
        prioridade_map = {'1': 'normal', '2': 'premium', '3': 'urgent'}
        prioridade = prioridade_map.get(prioridade_choice, 'normal')
        
        eco_input = input("Preferência por veículos elétricos? (s/N): ").strip().lower()
        preferencia_ambiental = eco_input == 's'
        
        try:
            tempo_max = float(input("Tempo máximo de espera (minutos) [15]: ").strip() or "15")
        except ValueError:
            tempo_max = 15.0
        
        request = RequestState(
            id="SINGLE_TRIP",
            origem=origem,
            destino=destino,
            passageiros=passageiros,
            timestamp=datetime.now(),
            prioridade=prioridade,
            preferencia_ambiental=preferencia_ambiental,
            tempo_max_espera=tempo_max,
            status='pending'
        )
        
        print("\n" + "-"*60)
        print("RESUMO DA VIAGEM")
        print("-"*60)
        origem_name = self.nodes[origem].get('name', f'Node {origem}')
        destino_name = self.nodes[destino].get('name', f'Node {destino}')
        print(f"Origem:               {origem_name} (ID: {origem})")
        print(f"Destino:              {destino_name} (ID: {destino})")
        print(f"Passageiros:          {passageiros}")
        print(f"Prioridade:           {prioridade.title()}")
        print(f"Preferência elétrica: {'Sim' if preferencia_ambiental else 'Não'}")
        print(f"Tempo máx. espera:    {tempo_max} min")
        print("-"*60)
        
        return request
    
    def get_node_neighbors(self, node_id: int) -> list:
        """Obtém vizinhos diretos de um nó usando o objeto Graph"""
        neighbors = self.graph.get_neighbors(node_id)
        return sorted(list(neighbors.keys()))
    
    def show_nearby_destinations(self, origem: int, max_results: int = 10):
        neighbors = self.get_node_neighbors(origem)
        
        if not neighbors:
            print("\nEste nó não tem conexões diretas")
            return
        
        print("\n" + "-"*60)
        print("DESTINOS PROXIMOS (Conexoes Diretas)")
        print("-"*60)
        
        for i, neighbor_id in enumerate(neighbors[:max_results], 1):
            name = self.nodes[neighbor_id].get('name', f'Node {neighbor_id}')
            print(f"{i}. ID {neighbor_id}: {name}")
        
        if len(neighbors) > max_results:
            print(f"\n... e mais {len(neighbors) - max_results} destinos")
        
        print("-"*60)


def run_single_trip_interactive(graph, nodes_dict, vehicles_data):
    from simulation.simulation_engine import SimulationEngine
    from config.config import GRAPH_FILE
    
    simulator = SingleTripSimulator(graph, nodes_dict)
    
    print("\n" + "="*60)
    print(" "*18 + "SIMULACAO DE VIAGEM UNICA")
    print("="*60)
    print("\nEsta opção permite simular uma única viagem de ponto A para B")
    print("O sistema mostrará todos os nós disponíveis e simulará o transporte")
    print("="*60)
    
    print("\nPASSO 1: Selecionar origem")
    origem = simulator.select_node_interactive("Escolha o nó de ORIGEM")
    
    if origem is None:
        print("\nOperacao cancelada")
        return
    
    show_nearby = input("\nMostrar destinos próximos? (s/N): ").strip().lower()
    if show_nearby == 's':
        simulator.show_nearby_destinations(origem)
    
    print("\nPASSO 2: Selecionar destino")
    destino = simulator.select_node_interactive("Escolha o nó de DESTINO")
    
    if destino is None:
        print("\nOperacao cancelada")
        return
    
    if origem == destino:
        print("\nErro: Origem e destino não podem ser iguais!")
        input("\nPressione ENTER para continuar...")
        return
    
    request = simulator.create_single_trip_request(origem, destino)
    
    confirm = input("\nExecutar simulação? (S/n): ").strip().lower()
    if confirm == 'n':
        print("\nSimulacao cancelada")
        return
    
    from core.menu import selecionar_algoritmo
    algoritmo = selecionar_algoritmo()
    
    print("\n" + "-"*60)
    print("A iniciar simulação...")
    print("-"*60)
    
    sim = SimulationEngine(GRAPH_FILE, {
        'duration_hours': 2,
        'time_step': 0.5,
        'requests_per_hour': 0,
        'auto_generate_requests': False,
        'search_algorithm': algoritmo
    })
    
    sim.initialize_fleet(vehicles_data)
    
    sim.state.requests[request.id] = request
    sim.state.total_requests = 1
    
    print(f"\nRequest '{request.id}' adicionado à simulação")
    print(f"  {origem} -> {destino} ({request.passageiros} passageiros, {request.prioridade})")
    
    try:
        sim.run(real_time=False)
    except KeyboardInterrupt:
        print("\n\nSimulação interrompida pelo utilizador")
    
    print("\n" + "="*60)
    print(" "*20 + "SIMULACAO CONCLUIDA")
    print("="*60)
    
    final_status = sim.state.requests[request.id].status
    print(f"\nEstado final do request: {final_status}")
    
    if final_status == 'completed':
        print("Viagem completada com sucesso!")
        req_data = sim.state.requests[request.id]
        print(f"  Tempo de espera: {req_data.tempo_espera:.1f} min")
        print(f"  Tempo de viagem: {req_data.tempo_viagem:.1f} min")
        if req_data.veiculo_atribuido:
            print(f"  Veículo: {req_data.veiculo_atribuido}")
    elif final_status == 'rejected':
        print("Viagem rejeitada (sem veículos disponíveis)")
    else:
        print(f"Viagem ficou no estado: {final_status}")


if __name__ == "__main__":
    print("Este módulo deve ser importado, não executado diretamente")
