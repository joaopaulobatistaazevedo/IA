import sys
import os
import json
import webbrowser

from interface.server import abrir_mapa
from taxigreen.dominio.fleet import adicionar_veiculo, listar_veiculos
from models.setup_inicial import setup

def menu_principal():
    """Menu principal do sistema"""
    print("\n" + "="*60)
    print(" "*20 + " TaxiGreen")
    print(" "*10 + "Sistema Inteligente de Gestão de Frota")
    print("="*60)
    
    while True:
        print("\n" + "─"*60)
        print("MENU PRINCIPAL")
        print("─"*60)
        print("1. Setup Inicial (primeira vez)")
        print("2. Executar Simulação Automática")
        print("3. Visualizar Mapa")
        print("4. Adicionar Veículo")
        print("5. Listar Veículos")
        print("6. Ver Métricas")
        print("7. Sair")
        print("─"*60)
        
        escolha = input("\nEscolha uma opção: ").strip()
        
        if escolha == '1':
            setup()
        elif escolha == '2':
            executar_simulacao_automatica()
        elif escolha == '3':
            mostrar_mapa()
        elif escolha == '4':
            adicionar_veiculo()
        elif escolha == '5':
            listar_veiculos()
        elif escolha == '6':
            ver_metricas()
        elif escolha == '7':
            print("\n Até breve!")
            break
        else:
            print("\n Opção inválida! Tente novamente.")


def mostrar_mapa():
    """Abre visualização do mapa no browser"""
    print("\n===  Visualização do Mapa ===")
    abrir_mapa()
    input("\nMapa aberto no browser. Pressione ENTER para voltar ao menu...")


def ver_metricas():
    """Visualiza métricas da última simulação"""
    from taxigreen.config.config import METRICS_FILE, SIMULATION_STATE_FILE
    
    print("\n=== Métricas do Sistema ===")
    
    if not os.path.exists(METRICS_FILE):
        print(" Nenhuma simulação executada ainda.")
        print("Execute uma simulação primeiro (opção 2).")
        input("\nPressione ENTER para continuar...")
        return
    
    try:
        with open(METRICS_FILE, 'r', encoding='utf-8') as f:
            metrics = json.load(f)
        
        print(f"\n{'─'*60}")
        print("MÉTRICAS OPERACIONAIS")
        print(f"{'─'*60}")
        
        print(f"Tempo de Simulação: {metrics.get('time', 0):.1f} min ({metrics.get('time', 0)/60:.1f}h)")
        print(f"Hora do Dia:        {metrics.get('hour', 0)}h")
        print(f"Tráfego:            {metrics.get('traffic', 'N/A')}")
        
        print(f"\n{'─'*60}")
        print("PEDIDOS")
        print(f"{'─'*60}")
        print(f"Total:              {metrics.get('total_requests', 0)}")
        print(f"Completados:        {metrics.get('completed', 0)}")
        print(f"Rejeitados:         {metrics.get('rejected', 0)}")
        
        if metrics.get('total_requests', 0) > 0:
            success_rate = metrics.get('completed', 0) / metrics.get('total_requests', 1) * 100
            print(f"Taxa de Sucesso:    {success_rate:.1f}%")
        
        print(f"\n{'─'*60}")
        print("OPERAÇÃO DA FROTA")
        print(f"{'─'*60}")
        print(f"KM Total:           {metrics.get('total_km', 0):.1f} km")
        print(f"KM Vazios:          {metrics.get('empty_km', 0):.1f} km")
        print(f"Rácio KM Vazios:    {metrics.get('empty_ratio', 0)*100:.1f}%")
        print(f"Custo Total:        €{metrics.get('total_cost', 0):.2f}")
        print(f"Emissões CO₂:       {metrics.get('total_co2', 0):.0f}g")
        
        print(f"\n{'─'*60}")
        print("DESEMPENHO")
        print(f"{'─'*60}")
        print(f"Tempo Espera Médio: {metrics.get('avg_wait', 0):.1f} min")
        print(f"Taxa de Ocupação:   {metrics.get('occupancy', 0)*100:.1f}%")
        
        print(f"\n{'─'*60}\n")
        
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
                    print(f"  Custo:      €{stats.get('cost', 0):.2f}")
                    print(f"  CO2:        {stats.get('co2', 0):.0f}g")
                    print()
        
    except Exception as e:
        print(f" Erro ao carregar métricas: {e}")
    
    input("\nPressione ENTER para continuar...")


def selecionar_algoritmo():
    """Permite ao utilizador escolher o algoritmo de pesquisa"""
    algoritmos = {
        '1': ('a_star', 'A* (A-Star)'),
        '2': ('uniformed_cost_search', 'Uniform Cost Search'),
        '3': ('bfs', 'Breadth-First Search (BFS)'),
        '4': ('dfs', 'Depth-First Search (DFS)'),
        '5': ('greedy_best_first', 'Greedy Best First'),
    }
    
    print("\n" + "─"*60)
    print("ESCOLHA O ALGORITMO DE PESQUISA")
    print("─"*60)
    for key, (_, nome) in algoritmos.items():
        print(f"{key}. {nome}")
    print("─"*60)
    
    while True:
        escolha = input("\nEscolha o algoritmo (1-5): ").strip()
        
        if escolha in algoritmos:
            algo_id, algo_nome = algoritmos[escolha]
            print(f"\n✓ Algoritmo selecionado: {algo_nome}")
            return algo_id
        else:
            print(" Opção inválida! Escolha entre 1 e 5.")


def executar_simulacao_automatica():
    """Executa simulação automática com motor de IA"""
    from models.simulation.simulation_engine import SimulationEngine
    from taxigreen.config.config import GRAPH_FILE, VEHICLES_FILE
    
    print("\n=== Simulação Automática ===")
    
    # Verificar se setup foi feito
    if not os.path.exists(VEHICLES_FILE):
        print(" Erro: Execute o Setup (opção 1) primeiro!")
        input("\nPressione ENTER para continuar...")
        return
    
    # Carregar veículos
    with open(VEHICLES_FILE, 'r', encoding='utf-8') as f:
        vehicles_data = json.load(f)
    
    # Selecionar algoritmo ANTES da configuração
    algoritmo = selecionar_algoritmo()
    
    # Configuração da simulação
    print("\n" + "─"*60)
    print("CONFIGURAÇÃO DA SIMULAÇÃO")
    print("─"*60)
    try:
        duration = float(input("Duração (horas) [2]: ") or "2")
        time_step = float(input("Passo de tempo (minutos) [0.5]: ") or "0.5")
        requests_rate = int(input("Pedidos por hora [15]: ") or "15")
        real_time_input = input("Simulação em tempo real? (s/N): ")
        real_time = real_time_input.lower() == 's'
    except ValueError:
        print(" Valores inválidos. Vou usar defaults.")
        duration, time_step, requests_rate, real_time = 2, 0.5, 15, False

    sim = SimulationEngine(GRAPH_FILE, {
        'duration_hours': duration,
        'time_step': time_step,
        'requests_per_hour': requests_rate,
        'auto_generate_requests': True,
        'search_algorithm': algoritmo  
    })
    
    # Inicializar frota
    sim.initialize_fleet(vehicles_data)
    
    # Executar
    print("\n" + "─"*60)
    print(" A iniciar simulação...")
    print("─"*60 + "\n")
    try:
        sim.run(real_time=real_time)
    except KeyboardInterrupt:
        print("\n\n Simulação interrompida pelo utilizador")
        sim.print_final_report()
    
    input("\nPressione ENTER para continuar...")