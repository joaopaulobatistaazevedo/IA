import sys
import os
import json
import webbrowser

from interface.server import iniciar_servidor_http
from models.setup_inicial import setup

def menu_principal():
    """Menu principal do sistema"""
    print("\n" + "="*60)
    print(" "*20 + "🚕 TaxiGreen")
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
            print("\n👋 Até breve!")
            break
        else:
            print("\n❌ Opção inválida! Tente novamente.")


def mostrar_mapa():
    """Abre visualização do mapa no browser"""
    print("\n=== 🗺️  Visualização do Mapa ===")
    iniciar_servidor_http()
    webbrowser.open("http://localhost:8000/index.html")
    input("\nMapa aberto no browser. Pressione ENTER para voltar ao menu...")


def adicionar_veiculo():
    """Adiciona novo veículo à frota"""
    from models.config import VEHICLES_FILE
    
    print("\n=== Adicionar Veículo ===")
    
    # Carregar veículos existentes
    if not os.path.exists(VEHICLES_FILE):
        print("❌ Erro: Execute o Setup primeiro!")
        return
    
    with open(VEHICLES_FILE, 'r', encoding='utf-8') as f:
        vehicles = json.load(f)
    
    # Pedir dados
    try:
        tipo = input("Tipo (EV/ICE): ").upper()
        if tipo not in ['EV', 'ICE']:
            print("Tipo inválido!")
            return
        
        lat = float(input("Latitude: "))
        lon = float(input("Longitude: "))
        capacity = int(input("Capacidade [4]: ") or "4")
        
        # Gerar ID
        count = sum(1 for v in vehicles if v['type'] == tipo)
        veh_id = f"{tipo}{count+1:02d}"
        
        # Criar veículo
        new_vehicle = {
            "id": veh_id,
            "type": tipo,
            "lat": lat,
            "lon": lon,
            "battery": 100.0,
            "state": "idle",
            "capacity": capacity
        }
        
        vehicles.append(new_vehicle)
        
        # Salvar
        with open(VEHICLES_FILE, 'w', encoding='utf-8') as f:
            json.dump(vehicles, f, indent=2, ensure_ascii=False)
        
        print(f"\n✓ Veículo {veh_id} adicionado com sucesso!")
        
    except ValueError:
        print("❌ Valores inválidos!")


def listar_veiculos():
    """Lista todos os veículos da frota"""
    from models.config import VEHICLES_FILE
    
    print("\n=== 📋 Frota de Veículos ===")
    
    if not os.path.exists(VEHICLES_FILE):
        print("❌ Nenhum veículo registado. Execute o Setup primeiro!")
        return
    
    with open(VEHICLES_FILE, 'r', encoding='utf-8') as f:
        vehicles = json.load(f)
    
    if not vehicles:
        print("Frota vazia.")
        return
    
    print(f"\nTotal: {len(vehicles)} veículos\n")
    
    for v in vehicles:
        print(f"{'='*50}")
        print(f"ID:        {v.get('id')}")
        print(f"Tipo:      {v.get('type')}")
        print(f"Posição:   ({v.get('lat'):.4f}, {v.get('lon'):.4f})")
        print(f"Estado:    {v.get('state', 'idle')}")
        print(f"Capacidade: {v.get('capacity', 4)} passageiros")
        
        if v.get('type') == 'EV':
            battery = v.get('battery', 100)
            print(f"Bateria:   {battery:.1f}%", end='')
            if battery < 25:
                print(" ⚠️  BAIXA")
            elif battery < 50:
                print(" ⚡")
            else:
                print(" ✓")
        else:
            print(f"Combustível: {v.get('battery', 100):.1f}%")
        
        # Estatísticas (se existirem)
        if 'stats' in v:
            stats = v['stats']
            print(f"\nEstatísticas:")
            print(f"  KM total:   {stats.get('km_total', 0):.1f}")
            print(f"  KM vazios:  {stats.get('km_empty', 0):.1f}")
            print(f"  Viagens:    {stats.get('requests', 0)}")
            print(f"  Custo:      €{stats.get('cost', 0):.2f}")
            print(f"  CO₂:        {stats.get('co2', 0):.1f}g")
    
    print(f"\n{'='*50}\n")
    input("Pressione ENTER para continuar...")


def ver_metricas():
    """Visualiza métricas da última simulação"""
    from models.config import METRICS_FILE, SIMULATION_STATE_FILE
    
    print("\n=== 📊 Métricas do Sistema ===")
    
    # Tentar carregar métricas
    if not os.path.exists(METRICS_FILE):
        print("❌ Nenhuma simulação executada ainda.")
        print("Execute uma simulação primeiro (opção 2).")
        input("\nPressione ENTER para continuar...")
        return
    
    try:
        with open(METRICS_FILE, 'r', encoding='utf-8') as f:
            metrics = json.load(f)
        
        # Mostrar métricas principais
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
        
        # Perguntar se quer ver detalhes por veículo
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
                    print(f"  CO₂:        {stats.get('co2', 0):.0f}g")
                    print()
        
    except Exception as e:
        print(f"❌ Erro ao carregar métricas: {e}")
    
    input("\nPressione ENTER para continuar...")


def executar_simulacao_automatica():
    """Executa simulação automática com motor de IA"""
    from models.simulate import SimulationEngine
    from models.config import GRAPH_FILE, VEHICLES_FILE
    
    print("\n=== 🚕 Simulação Automática ===")
    
    # Verificar se setup foi feito
    if not os.path.exists(VEHICLES_FILE):
        print("❌ Erro: Execute o Setup (opção 1) primeiro!")
        return
    
    # Carregar veículos
    with open(VEHICLES_FILE, 'r', encoding='utf-8') as f:
        vehicles_data = json.load(f)
    
    # Configuração da simulação
    print("\nConfiguração:")
    try:
        duration = float(input("Duração (horas) [2]: ") or "2")
        time_step = float(input("Passo de tempo (minutos) [0.5]: ") or "0.5")
        requests_rate = int(input("Pedidos por hora [15]: ") or "15")
        real_time_input = input("Simulação em tempo real? (s/N): ")
        real_time = real_time_input.lower() == 's'
    except ValueError:
        print("Valores inválidos. Usando defaults.")
        duration, time_step, requests_rate, real_time = 2, 0.5, 15, False
    
    # Criar simulação
    sim = SimulationEngine(GRAPH_FILE, {
        'duration_hours': duration,
        'time_step': time_step,
        'requests_per_hour': requests_rate,
        'auto_generate_requests': True
    })
    
    # Inicializar frota
    sim.initialize_fleet(vehicles_data)
    
    # Executar
    print("\n🚀 Iniciando simulação...\n")
    try:
        sim.run(real_time=real_time)
    except KeyboardInterrupt:
        print("\n\n⏸️  Simulação interrompida pelo utilizador")
        sim.print_final_report()
    
    input("\nPressione ENTER para continuar...")