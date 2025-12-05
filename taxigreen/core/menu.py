import sys
import os
import json
import webbrowser

from interface.server import abrir_mapa
from domain.fleet import adicionar_veiculo, listar_veiculos
from infraestructure.setup_inicial import setup

def menu_principal():
    print("\n" + "="*60)
    print(" "*20 + "TaxiGreen")
    print(" "*10 + "Sistema Inteligente de Gestão de Frota")
    print("="*60)
    
    while True:
        print("\n" + "-"*60)
        print("MENU PRINCIPAL")
        print("-"*60)
        print("1. Setup Inicial (primeira vez)")
        print("2. Executar Simulação Automática")
        print("3. Simulação com Requests Predefinidas")
        print("4. Simular Viagem Única (A -> B)")
        print("5. Gestão de Ficheiros de Requests")
        print("6. Benchmark de Algoritmos")
        print("7. Visualizar Mapa")
        print("8. Adicionar Veículo")
        print("9. Listar Veículos")
        print("10. Ver Métricas")
        print("11. Sair")
        print("-"*60)
        
        escolha = input("\nEscolha uma opção: ").strip()
        
        if escolha == '1':
            setup()
        elif escolha == '2':
            executar_simulacao_automatica()
        elif escolha == '3':
            executar_simulacao_requests_predefinidas()
        elif escolha == '4':
            executar_viagem_unica()
        elif escolha == '5':
            gerir_ficheiros_requests()
        elif escolha == '6':
            executar_benchmark()
        elif escolha == '7':
            mostrar_mapa()
        elif escolha == '8':
            adicionar_veiculo()
        elif escolha == '9':
            listar_veiculos()
        elif escolha == '10':
            ver_metricas()
        elif escolha == '11':
            print("\nAté breve!")
            break
        else:
            print("\nOpção inválida! Tente novamente.")


def mostrar_mapa():
    print("\n=== Visualização do Mapa ===")
    abrir_mapa()
    input("\nMapa aberto no browser. Pressione ENTER para voltar ao menu...")


def ver_metricas():
    from config.config import METRICS_FILE, SIMULATION_STATE_FILE
    
    print("\n=== Métricas do Sistema ===")
    
    if not os.path.exists(METRICS_FILE):
        print("Nenhuma simulação executada ainda.")
        print("Execute uma simulação primeiro (opção 2).")
        input("\nPressione ENTER para continuar...")
        return
    
    try:
        with open(METRICS_FILE, 'r', encoding='utf-8') as f:
            metrics = json.load(f)
        
        print(f"\n{'-'*60}")
        print("MÉTRICAS OPERACIONAIS")
        print(f"{'-'*60}")
        
        print(f"Tempo de Simulação: {metrics.get('time', 0):.1f} min ({metrics.get('time', 0)/60:.1f}h)")
        print(f"Hora do Dia:        {metrics.get('hour', 0)}h")
        print(f"Tráfego:            {metrics.get('traffic', 'N/A')}")
        
        print(f"\n{'-'*60}")
        print("PEDIDOS")
        print(f"{'-'*60}")
        print(f"Total:              {metrics.get('total_requests', 0)}")
        print(f"Completados:        {metrics.get('completed', 0)}")
        print(f"Rejeitados:         {metrics.get('rejected', 0)}")
        
        if metrics.get('total_requests', 0) > 0:
            success_rate = metrics.get('completed', 0) / metrics.get('total_requests', 1) * 100
            print(f"Taxa de Sucesso:    {success_rate:.1f}%")
        
        print(f"\n{'-'*60}")
        print("OPERAÇÃO DA FROTA")
        print(f"{'-'*60}")
        print(f"KM Total:           {metrics.get('total_km', 0):.1f} km")
        print(f"KM Vazios:          {metrics.get('empty_km', 0):.1f} km")
        print(f"Rácio KM Vazios:    {metrics.get('empty_ratio', 0)*100:.1f}%")
        print(f"Custo Total:        {metrics.get('total_cost', 0):.2f} EUR")
        print(f"Emissões CO2:       {metrics.get('total_co2', 0):.0f}g")
        
        print(f"\n{'-'*60}")
        print("DESEMPENHO")
        print(f"{'-'*60}")
        print(f"Tempo Espera Médio: {metrics.get('avg_wait', 0):.1f} min")
        print(f"Taxa de Ocupação:   {metrics.get('occupancy', 0)*100:.1f}%")
        
        print(f"\n{'-'*60}\n")
        
        if input("Ver estatísticas por veículo? (s/N): ").lower() == 's':
            if os.path.exists(SIMULATION_STATE_FILE):
                with open(SIMULATION_STATE_FILE, 'r', encoding='utf-8') as f:
                    state = json.load(f)
                
                print(f"\n{'='*60}")
                print("ESTATÍSTICAS POR VEÍCULO")
                print(f"{'='*60}\n")
                
                for v in state.get('vehicles', []):
                    stats = v.get('stats', {})
                    print(f"{v.get('id')} ({v.get('type')}):")
                    print(f"  Estado:     {v.get('state')}")
                    print(f"  Viagens:    {stats.get('requests', 0)}")
                    print(f"  KM total:   {stats.get('km_total', 0):.1f}")
                    print(f"  KM vazios:  {stats.get('km_empty', 0):.1f}")
                    print(f"  Custo:      {stats.get('cost', 0):.2f} EUR")
                    print(f"  CO2:        {stats.get('co2', 0):.0f}g")
                    print()
        
    except Exception as e:
        print(f"Erro ao carregar métricas: {e}")
    
    input("\nPressione ENTER para continuar...")


def selecionar_algoritmo():
    algoritmos = {
        '1': ('a_star', 'A* (A-Star)'),
        '2': ('greedy_best_first', 'Greedy Best First'),
        '3': ('uniform_cost_search', 'Uniform Cost Search'),
        '4': ('bfs', 'Breadth-First Search (BFS)'),
        '5': ('dfs', 'Depth-First Search (DFS)'),
    }
    
    print("\n" + "-"*60)
    print("ESCOLHA O ALGORITMO DE PESQUISA")
    print("-"*60)
    for key, (_, nome) in algoritmos.items():
        print(f"{key}. {nome}")
    print("-"*60)
    
    while True:
        escolha = input("\nEscolha o algoritmo (1-5) [1]: ").strip() or '1'
        
        if escolha in algoritmos:
            algo_id, algo_nome = algoritmos[escolha]
            print(f"\nAlgoritmo selecionado: {algo_nome}")
            return algo_id
        else:
            print("Opção inválida! Escolha entre 1 e 5.")


def executar_benchmark():
    """Executa o benchmark de algoritmos"""
    from tests.algorithm_benchmark import run_benchmark_interactive
    
    try:
        run_benchmark_interactive()
    except Exception as e:
        print(f"\nErro ao executar benchmark: {e}")
        import traceback
        traceback.print_exc()
    
    input("\nPressione ENTER para continuar...")


def executar_simulacao_automatica():
    from simulation.simulation_engine import SimulationEngine
    from config.config import GRAPH_FILE, VEHICLES_FILE
    
    print("\n=== Simulação Automática ===")
    
    if not os.path.exists(VEHICLES_FILE):
        print("Erro: Execute o Setup (opção 1) primeiro!")
        input("\nPressione ENTER para continuar...")
        return
    
    with open(VEHICLES_FILE, 'r', encoding='utf-8') as f:
        vehicles_data = json.load(f)
    
    algoritmo = selecionar_algoritmo()
    
    print("\n" + "-"*60)
    print("CONFIGURAÇÃO DA SIMULAÇÃO")
    print("-"*60)
    
    try:
        duration = float(input("Duração (horas) [2]: ") or "2")
        time_step = float(input("Passo de tempo (minutos) [0.5]: ") or "0.5")
        requests_rate = int(input("Pedidos por hora [15]: ") or "15")
        real_time = input("Simulação em tempo real? (s/N): ").lower() == 's'
    except ValueError:
        print("Valores inválidos. Vou usar defaults.")
        duration, time_step, requests_rate, real_time = 2, 0.5, 15, False

    sim = SimulationEngine(GRAPH_FILE, {
        'duration_hours': duration,
        'time_step': time_step,
        'requests_per_hour': requests_rate,
        'auto_generate_requests': True,
        'search_algorithm': algoritmo  
    })
    
    sim.initialize_fleet(vehicles_data)
    
    print("\n" + "-"*60)
    print("A iniciar simulação...")
    print("-"*60 + "\n")
    
    try:
        sim.run(real_time=real_time)
    except KeyboardInterrupt:
        print("\n\nSimulação interrompida pelo utilizador")
        sim.print_final_report()
    
    input("\nPressione ENTER para continuar...")


def executar_simulacao_requests_predefinidas():
    from simulation.simulation_engine import SimulationEngine
    from simulation.request_loader import RequestLoader
    from simulation.graph_loader import GraphLoader
    from config.config import GRAPH_FILE, VEHICLES_FILE
    
    print("\n=== Simulação com Requests Predefinidas ===")
    
    if not os.path.exists(VEHICLES_FILE):
        print("\nErro: Execute o Setup (opção 1) primeiro!")
        input("\nPressione ENTER para continuar...")
        return
    
    with open(VEHICLES_FILE, 'r', encoding='utf-8') as f:
        vehicles_data = json.load(f)
    
    graph, nodes = GraphLoader.load(GRAPH_FILE)
    loader = RequestLoader()
    files = loader.list_available_files()
    
    print("\nFicheiros disponíveis:")
    for i, f in enumerate(files, 1):
        print(f"{i}. {f}")
    print(f"{len(files)+1}. Criar novo ficheiro")
    
    try:
        idx = int(input("\nEscolha uma opção: ").strip()) - 1
        
        if idx == len(files):
            new_file = loader.create_new_file_interactive()
            if not new_file:
                return
            filename = os.path.basename(new_file)
        elif 0 <= idx < len(files):
            filename = files[idx]
        else:
            print("Número inválido")
            input("\nPressione ENTER para continuar...")
            return
        
        requests = loader.load_from_file(filename)
        valid, invalid, errors = loader.validate_requests(requests, nodes)
        
        if errors:
            print("\nAvisos:")
            for err in errors[:3]:
                print(f"  {err}")
            if not valid:
                input("\nPressione ENTER para continuar...")
                return
        
        print(f"\n{len(valid)} requests válidos carregados")
        
        algoritmo = selecionar_algoritmo()
        
        sim = SimulationEngine(GRAPH_FILE, {
            'duration_hours': 3,
            'time_step': 0.5,
            'requests_per_hour': 0,
            'auto_generate_requests': False,
            'search_algorithm': algoritmo
        })
        
        sim.initialize_fleet(vehicles_data)
        
        for req in valid:
            sim.state.requests[req.id] = req
        sim.state.total_requests = len(valid)
        
        print("\nA iniciar simulação...")
        sim.run(real_time=False)
        
        completed = sum(1 for r in valid if sim.state.requests[r.id].status == 'completed')
        print(f"\nCompletados: {completed}/{len(valid)}")
        
    except Exception as e:
        print(f"\nErro: {e}")
    
    input("\nPressione ENTER para continuar...")


def executar_viagem_unica():
    from simulation.single_trip import run_single_trip_interactive
    from simulation.graph_loader import GraphLoader
    from config.config import GRAPH_FILE, VEHICLES_FILE
    
    if not os.path.exists(VEHICLES_FILE):
        print("\nErro: Execute o Setup (opção 1) primeiro!")
        input("\nPressione ENTER para continuar...")
        return
    
    graph, nodes = GraphLoader.load(GRAPH_FILE)
    with open(VEHICLES_FILE, 'r', encoding='utf-8') as f:
        vehicles_data = json.load(f)
    
    run_single_trip_interactive(graph, nodes, vehicles_data)
    input("\nPressione ENTER para continuar...")


def gerir_ficheiros_requests():
    from simulation.request_loader import show_requests_menu
    show_requests_menu()


if __name__ == "__main__":
    menu_principal()