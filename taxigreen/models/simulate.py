"""
TaxiGreen - Motor de Simulação
Sistema de simulação dinâmica para gestão inteligente de frota de táxis
"""

import json
import random
import time
from datetime import datetime
from typing import List, Dict, Tuple, Optional
import os

from config import *
from models.systemState import SystemState
from models.vehicle import VehicleState
from models.request import RequestState
from models.graph_search import Graph, find_best_vehicle_for_request, a_star


class SimulationEngine:
    """
    Motor de simulação automática do sistema TaxiGreen.
    
    Responsabilidades:
    - Gerar pedidos dinamicamente baseados em padrões realistas
    - Alocar veículos aos pedidos de forma inteligente
    - Gerir autonomia e manutenção da frota
    - Coletar métricas de desempenho
    """
    
    def __init__(self, graph_file: str, config_override: dict = None):
        """
        Inicializa o motor de simulação.
        """
        self._load_city_graph(graph_file)
        self._initialize_system_state()
        self._setup_configuration(config_override)
        self._setup_logging()
    
    # ========== INICIALIZAÇÃO ==========
    
    def _load_city_graph(self, graph_file: str):
        """Carrega o grafo da cidade a partir do ficheiro JSON."""
        with open(graph_file, 'r', encoding='utf-8') as f:
            graph_data = json.load(f)
        
        nodes_list = graph_data.get('nodes', [])
        edges_list = graph_data.get('edges', [])
        
        self.nodes_dict = {node['id']: node for node in nodes_list}
        self.graph = Graph(self.nodes_dict, edges_list)
    
    def _initialize_system_state(self):
        """Inicializa o estado global do sistema."""
        self.state = SystemState()
    
    def _setup_configuration(self, config_override: dict = None):
        """Configura parâmetros da simulação."""
        self.config = {
            'duration_hours': 8,           # Duração total da simulação
            'start_hour': 8,               # Hora de início (8h da manhã)
            'time_step': 1.0,              # Passo de tempo (minutos)
            'auto_generate_requests': True,
            'requests_per_hour': REQUESTS_PER_HOUR_BASE,
            'rush_hour_multiplier': RUSH_HOUR_MULTIPLIER,
        }
        
        if config_override:
            self.config.update(config_override)
    
    def _setup_logging(self):
        """Configura sistema de logging."""
        self.log_file = open(LOG_FILE, 'w', encoding='utf-8')
        self.log("=" * 60)
        self.log("TaxiGreen Simulation Engine")
        self.log("=" * 60)
    
    def log(self, message: str):
        """
        Escreve mensagem no log com timestamp.
        
        Args:
            message: Mensagem a ser registada
        """
        timestamp = datetime.now().strftime('%H:%M:%S')
        log_msg = f"[{timestamp}] {message}"
        print(log_msg)
        
        if hasattr(self, 'log_file'):
            self.log_file.write(log_msg + '\n')
            self.log_file.flush()
    
    # ========== GESTÃO DA FROTA ==========
    
    def initialize_fleet(self, vehicles_data: List[dict]):
        """
        Inicializa a frota de veículos no sistema.
        
        Args:
            vehicles_data: Lista de dicionários com dados dos veículos
        """
        self.log(f"\nInitializing fleet: {len(vehicles_data)} vehicles")
        self.log("-" * 60)
        
        for vehicle_data in vehicles_data:
            vehicle = self._create_vehicle_from_data(vehicle_data)
            self.state.vehicles[vehicle.id] = vehicle
            self.log(f"  ✓ {vehicle.id} ({vehicle.tipo}) - Node {vehicle.node_atual}")
        
        self.log("-" * 60)
    
    def _create_vehicle_from_data(self, vehicle_data: dict) -> VehicleState:
        """Cria um objeto VehicleState a partir de dados."""
        return VehicleState(
            id=vehicle_data['id'],
            tipo=vehicle_data['type'],
            node_atual=self.graph.closest_node_to_coords(
                vehicle_data['lat'], 
                vehicle_data['lon']
            ),
            lat=vehicle_data['lat'],
            lon=vehicle_data['lon'],
            autonomia=vehicle_data.get('battery', 100.0) if vehicle_data['type'] == 'EV' else 100.0,
            capacidade=vehicle_data.get('capacity', 4),
            estado='idle'
        )
    
    # ========== GERAÇÃO DE PEDIDOS ==========
    
    def generate_random_request(self) -> RequestState:
        """
        Gera um pedido aleatório baseado em padrões realistas.
        
        Considera:
        - Hora do dia (rush hour aumenta pedidos premium/urgent)
        - Preferências ambientais (30% preferem veículos elétricos)
        - Número de passageiros (1-3, maioria 1-2)
        
        Returns:
            RequestState com os dados do pedido gerado
        """
        origem, destino = self._select_random_locations()
        prioridade = self._determine_priority()
        
        request = RequestState(
            id=f"R{self.state.total_requests + 1:04d}",
            origem=origem,
            destino=destino,
            passageiros=random.randint(1, 3),
            timestamp=datetime.now(),
            prioridade=prioridade,
            preferencia_ambiental=random.random() < 0.30,  # 30% eco-friendly
            status='pending'
        )
        
        return request
    
    def _select_random_locations(self) -> Tuple[int, int]:
        """Seleciona origem e destino aleatórios (diferentes)."""
        node_ids = list(self.nodes_dict.keys())
        return random.sample(node_ids, 2)
    
    def _determine_priority(self) -> str:
        """
        Determina prioridade do pedido baseado na hora do dia.
        
        Em hora de ponta:
        - 8% urgent, 15% premium, 77% normal
        
        Fora de hora de ponta:
        - 5% urgent, 10% premium, 85% normal
        """
        is_rush = self.state.is_rush_hour()
        
        urgent_prob = 0.08 if is_rush else 0.05
        premium_prob = 0.15 if is_rush else 0.10
        
        rand = random.random()
        
        if rand < urgent_prob:
            return 'urgent'
        elif rand < urgent_prob + premium_prob:
            return 'premium'
        else:
            return 'normal'
    
    def _calculate_requests_for_step(self) -> int:
        """
        Calcula quantos pedidos devem ser gerados neste passo de simulação.
        
        Usa distribuição de Poisson simplificada baseada em:
        - Taxa base de pedidos por hora
        - Multiplicador de hora de ponta (2.5x)
        - Passo de tempo da simulação
        
        Returns:
            0 ou 1 (número de pedidos a gerar)
        """
        requests_per_minute = self.config['requests_per_hour'] / 60
        
        if self.state.is_rush_hour():
            requests_per_minute *= self.config['rush_hour_multiplier']
        
        probability = requests_per_minute * self.config['time_step']
        
        return 1 if random.random() < probability else 0
    
    # ========== PROCESSAMENTO DE PEDIDOS ==========
    
    def process_pending_requests(self):
        """
        Processa todos os pedidos pendentes e aloca veículos.
        
        Algoritmo:
        1. Obtém pedidos pendentes (ordenados por prioridade)
        2. Obtém veículos disponíveis
        3. Para cada pedido, encontra o melhor veículo
        4. Atribui e executa o plano de rota
        """
        pending_requests = self.state.get_pending_requests()
        available_vehicles = self.state.get_available_vehicles()
        
        if not pending_requests:
            return
        
        self.log(f"\nProcessing {len(pending_requests)} requests | "
                f"{len(available_vehicles)} vehicles available")
        
        for request in pending_requests:
            if not available_vehicles:
                self._reject_request(request, "No vehicles available")
                continue
            
            vehicle, plan = self._find_best_vehicle(request, available_vehicles)
            
            if vehicle is None:
                self._reject_request(request, "No suitable vehicle found")
                continue
            
            self._assign_and_execute(request, vehicle, plan)
            available_vehicles.remove(vehicle)
    
    def _find_best_vehicle(
        self, 
        request: RequestState, 
        available_vehicles: List[VehicleState]
    ) -> Tuple[Optional[VehicleState], Optional[dict]]:
        """
        Encontra o melhor veículo para atender um pedido.
        
        Usa algoritmo de score multi-critério considerando:
        - Custo operacional
        - Tempo de resposta
        - Preferências ambientais
        - Quilómetros vazios
        """
        return find_best_vehicle_for_request(
            available_vehicles,
            request,
            self.graph,
            self.state.condicao_trafego
        )
    
    def _reject_request(self, request: RequestState, reason: str):
        """Rejeita um pedido e regista a razão."""
        self.log(f"  ✗ {request.id} REJECTED - {reason}")
        request.status = 'rejected'
        self.state.rejected_requests += 1
    
    # ========== EXECUÇÃO DE ROTAS ==========
    
    def _assign_and_execute(
        self, 
        request: RequestState, 
        vehicle: VehicleState, 
        plan: dict
    ):
        """
        Atribui pedido a veículo e executa o plano completo.
        
        Fases:
        1. Atribuição (veículo fica 'em_rota')
        2. Movimento até pickup (km vazios)
        3. Pickup do passageiro
        4. Movimento até destino
        5. Conclusão do pedido
        """
        self._log_assignment(request, vehicle, plan)
        
        # Fase 1: Atribuição
        request.status = 'assigned'
        request.veiculo_atribuido = vehicle.id
        request.custo_estimado = plan['total_cost']
        request.tempo_viagem = plan['total_time']
        
        vehicle.estado = 'em_rota'
        vehicle.pedido_atribuido = request.id
        vehicle.destino = request.origem
        
        # Fase 2: Ir até pickup
        self._execute_route(vehicle, plan['to_pickup'], is_empty=True)
        
        # Fase 3: Pickup
        self._pickup_passenger(vehicle, request)
        
        # Fase 4: Ir até destino
        self._execute_route(vehicle, plan['to_dest'], is_empty=False)
        
        # Fase 5: Conclusão
        self._complete_request(request, vehicle)
    
    def _log_assignment(self, request: RequestState, vehicle: VehicleState, plan: dict):
        """Regista informação da atribuição no log."""
        self.log(f"  ✓ {request.id} → {vehicle.id}")
        self.log(f"    Route: Node {vehicle.node_atual} → {request.origem} → {request.destino}")
        self.log(f"    Cost: €{plan['total_cost']:.2f} | Time: {plan['total_time']:.1f}min")
    
    def _execute_route(self, vehicle: VehicleState, route_result, is_empty: bool):
        """
        Executa um segmento de rota.
        
        Args:
            vehicle: Veículo que executa a rota
            route_result: Resultado do algoritmo A* com caminho e custos
            is_empty: True se veículo está vazio (conta como km vazios)
        """
        distance = route_result.distance
        travel_time = route_result.time
        cost = route_result.cost
        
        # Atualizar estado do veículo
        vehicle.autonomia = route_result.battery_after
        vehicle.km_percorridos += distance
        vehicle.tempo_operacao += travel_time
        vehicle.custo_total += cost
        
        if is_empty:
            vehicle.km_vazios += distance
        
        # Calcular emissões (apenas ICE)
        if vehicle.tipo == 'ICE':
            vehicle.co2_emitido += distance * CO2_ICE
        
        # Atualizar posição
        self._update_vehicle_position(vehicle, route_result.path)
        
        # Avançar tempo da simulação
        self.state.tempo_atual += travel_time
    
    def _update_vehicle_position(self, vehicle: VehicleState, path: List[int]):
        """Atualiza posição do veículo para o último nó do caminho."""
        if not path:
            return
        
        last_node_id = path[-1]
        vehicle.node_atual = last_node_id
        
        node_data = self.nodes_dict.get(last_node_id, {})
        vehicle.lat = node_data.get('lat', vehicle.lat)
        vehicle.lon = node_data.get('lon', vehicle.lon)
    
    def _pickup_passenger(self, vehicle: VehicleState, request: RequestState):
        """Executa pickup do passageiro."""
        vehicle.estado = 'com_passageiro'
        vehicle.passageiros_atuais = request.passageiros
        request.status = 'in_progress'
    
    def _complete_request(self, request: RequestState, vehicle: VehicleState):
        """Completa um pedido e liberta o veículo."""
        request.status = 'completed'
        request.tempo_viagem = self.state.tempo_atual - request.tempo_espera
        
        vehicle.estado = 'idle'
        vehicle.passageiros_atuais = 0
        vehicle.pedido_atribuido = None
        vehicle.destino = None
        vehicle.pedidos_completados += 1
        
        self.state.completed_requests += 1
        
        self.log(f"  ✓ {request.id} COMPLETED")
    
    # ========== MANUTENÇÃO DE VEÍCULOS ==========
    
    def check_vehicle_maintenance(self):
        """Verifica se veículos idle precisam de recarga/abastecimento."""
        for vehicle in self.state.vehicles.values():
            if vehicle.estado == 'idle' and vehicle.precisa_recarga():
                self._send_to_service_station(vehicle)
    
    def _send_to_service_station(self, vehicle: VehicleState):
        """
        Envia veículo para estação de serviço mais próxima.
        
        - EV → Estação de recarga (15 min)
        - ICE → Posto de combustível (5 min)
        """
        station_node = self._find_nearest_service_station(vehicle)
        
        if not station_node:
            self.log(f"  ⚠️ {vehicle.id} - No service station found!")
            return
        
        self.log(f"  ⚡ {vehicle.id} → Service station (Node {station_node})")
        
        # Ir até estação
        route = a_star(
            self.graph, 
            vehicle.node_atual, 
            station_node,
            vehicle.tipo, 
            vehicle.autonomia
        )
        
        if not route:
            return
        
        self._execute_route(vehicle, route, is_empty=True)
        
        # Recarregar/Abastecer
        self._perform_service(vehicle)
        
        self.log(f"  ✓ {vehicle.id} serviced - Battery: {vehicle.autonomia:.0f}%")
    
    def _find_nearest_service_station(self, vehicle: VehicleState) -> Optional[int]:
        """Encontra estação de serviço mais próxima adequada ao tipo de veículo."""
        closest_station = None
        closest_dist = float('inf')
        
        for node_id, node_data in self.nodes_dict.items():
            is_ev_charger = vehicle.tipo == 'EV' and node_data.get('charger')
            is_fuel_station = vehicle.tipo == 'ICE' and node_data.get('fuel')
            
            if is_ev_charger or is_fuel_station:
                dist = self.graph.heuristic_euclidean(vehicle.node_atual, node_id)
                if dist < closest_dist:
                    closest_dist = dist
                    closest_station = node_id
        
        return closest_station
    
    def _perform_service(self, vehicle: VehicleState):
        """Executa recarga/abastecimento do veículo."""
        if vehicle.tipo == 'EV':
            vehicle.estado = 'a_carregar'
            service_time = RECHARGE_TIME
        else:
            vehicle.estado = 'a_abastecer'
            service_time = REFUEL_TIME
        
        vehicle.tempo_operacao += service_time
        self.state.tempo_atual += service_time
        vehicle.autonomia = MAX_BATTERY
        vehicle.estado = 'idle'
    
    # ========== SIMULAÇÃO ==========
    
    def simulation_step(self):
        """
        Executa um passo da simulação.
        
        Sequência:
        1. Atualizar hora do dia e condições de tráfego
        2. Incrementar tempo de espera de pedidos pendentes
        3. Gerar novos pedidos (se automático)
        4. Processar pedidos pendentes
        5. Verificar manutenção de veículos
        6. Atualizar métricas
        7. Salvar estado para visualização
        """
        self._update_simulation_time()
        self._update_traffic_conditions()
        self._increment_waiting_times()
        self._generate_new_requests()
        self.process_pending_requests()
        self.check_vehicle_maintenance()
        self._update_and_save_state()
    
    def _update_simulation_time(self):
        """Atualiza hora do dia baseada no tempo decorrido."""
        minutes_total = self.config['start_hour'] * 60 + self.state.tempo_atual
        self.state.hora_dia = int((minutes_total / 60) % 24)
    
    def _update_traffic_conditions(self):
        """Atualiza condições de tráfego baseadas na hora."""
        hour = self.state.hora_dia
        
        if self.state.is_rush_hour():
            self.state.condicao_trafego = 'congestionado'
        elif 0 <= hour < 6 or 22 <= hour < 24:
            self.state.condicao_trafego = 'livre'
        else:
            self.state.condicao_trafego = 'moderado'
    
    def _increment_waiting_times(self):
        """Incrementa tempo de espera dos pedidos pendentes."""
        for request in self.state.get_pending_requests():
            request.tempo_espera += self.config['time_step']
    
    def _generate_new_requests(self):
        """Gera novos pedidos se geração automática estiver ativa."""
        if not self.config['auto_generate_requests']:
            return
        
        num_requests = self._calculate_requests_for_step()
        
        for _ in range(num_requests):
            new_request = self.generate_random_request()
            self.state.requests[new_request.id] = new_request
            self.state.total_requests += 1
    
    def _update_and_save_state(self):
        """Atualiza métricas e salva estado para visualização."""
        self.state.update_metrics()
        self._save_state_for_visualization()
    
    def _save_state_for_visualization(self):
        """Salva estado atual em ficheiros JSON para a interface."""
        # Veículos
        vehicles_data = [v.to_dict() for v in self.state.vehicles.values()]
        with open(VEHICLES_FILE, 'w', encoding='utf-8') as f:
            json.dump(vehicles_data, f, indent=2, ensure_ascii=False)
        
        # Estado completo
        self.state.save_to_file(SIMULATION_STATE_FILE)
        
        # Métricas
        metrics = self.state.to_dict()['metrics']
        metrics.update({
            'time': round(self.state.tempo_atual, 2),
            'hour': self.state.hora_dia,
            'traffic': self.state.condicao_trafego
        })
        
        with open(METRICS_FILE, 'w', encoding='utf-8') as f:
            json.dump(metrics, f, indent=2, ensure_ascii=False)
    
    # ========== EXECUÇÃO COMPLETA ==========
    
    def run(self, real_time: bool = False):
        """
        Executa a simulação completa.
        
        Args:
            real_time: Se True, simula em tempo real (com delays)
        """
        duration_minutes = self.config['duration_hours'] * 60
        total_steps = int(duration_minutes / self.config['time_step'])
        
        self._print_simulation_header(total_steps)
        
        start_time = time.time()
        
        for step in range(total_steps):
            self.simulation_step()
            
            if step % 30 == 0:
                self._print_progress(step, total_steps)
            
            if real_time:
                time.sleep(self.config['time_step'] * 60 / SIMULATION_SPEED)
        
        elapsed = time.time() - start_time
        self._print_simulation_footer(elapsed)
        
        self.log_file.close()
    
    def _print_simulation_header(self, total_steps: int):
        """Imprime cabeçalho da simulação."""
        self.log(f"\nStarting simulation")
        self.log(f"Duration: {self.config['duration_hours']}h ({total_steps} steps)")
        self.log(f"Fleet size: {len(self.state.vehicles)} vehicles")
        self.log(f"Start time: {self.config['start_hour']:02d}:00")
        self.log("=" * 60 + "\n")
    
    def _print_progress(self, step: int, total_steps: int):
        """Imprime progresso periódico da simulação."""
        self.log(
            f"[Step {step}/{total_steps}] "
            f"Time: {self.state.tempo_atual/60:.1f}h | "
            f"Requests: {self.state.completed_requests}/{self.state.total_requests} | "
            f"Occupancy: {self.state.fleet_occupancy:.1%}"
        )
    
    def _print_simulation_footer(self, elapsed: float):
        """Imprime rodapé da simulação."""
        self.log("\n" + "=" * 60)
        self.log("SIMULATION COMPLETED")
        self.log(f"Elapsed time: {elapsed:.1f}s")
        self.log("=" * 60)
        self.print_final_report()
    
    # ========== RELATÓRIO FINAL ==========
    
    def print_final_report(self):
        """Imprime relatório final com todas as métricas."""
        metrics = self.state.to_dict()['metrics']
        
        self._print_requests_summary(metrics)
        self._print_operational_metrics(metrics)
        self._print_performance_metrics(metrics)
        self._print_vehicle_statistics()
    
    def _print_requests_summary(self, metrics: dict):
        """Imprime resumo de pedidos."""
        total = metrics['total_requests']
        completed = metrics['completed']
        rejected = metrics['rejected']
        
        success_rate = (completed / max(1, total)) * 100
        rejection_rate = (rejected / max(1, total)) * 100
        
        self.log("\n" + "=" * 60)
        self.log("REQUESTS SUMMARY")
        self.log("=" * 60)
        self.log(f"Total:     {total}")
        self.log(f"Completed: {completed} ({success_rate:.1f}%)")
        self.log(f"Rejected:  {rejected} ({rejection_rate:.1f}%)")
    
    def _print_operational_metrics(self, metrics: dict):
        """Imprime métricas operacionais."""
        self.log("\n" + "=" * 60)
        self.log("OPERATIONAL METRICS")
        self.log("=" * 60)
        self.log(f"Total KM:       {metrics['total_km']:.1f} km")
        self.log(f"Empty KM:       {metrics['empty_km']:.1f} km ({metrics['empty_ratio']*100:.1f}%)")
        self.log(f"Total Cost:     €{metrics['total_cost']:.2f}")
        self.log(f"CO₂ Emissions:  {metrics['total_co2']:.0f} g")
    
    def _print_performance_metrics(self, metrics: dict):
        """Imprime métricas de desempenho."""
        self.log("\n" + "=" * 60)
        self.log("PERFORMANCE METRICS")
        self.log("=" * 60)
        self.log(f"Avg Wait Time:  {metrics['avg_wait']:.1f} min")
        self.log(f"Fleet Occupancy: {metrics['occupancy']*100:.1f}%")
    
    def _print_vehicle_statistics(self):
        """Imprime estatísticas individuais por veículo."""
        self.log("\n" + "=" * 60)
        self.log("VEHICLE STATISTICS")
        self.log("=" * 60)
        
        for vehicle in self.state.vehicles.values():
            empty_ratio = (vehicle.km_vazios / max(1, vehicle.km_percorridos)) * 100
            
            self.log(f"\n{vehicle.id} ({vehicle.tipo})")
            self.log(f"  Trips:      {vehicle.pedidos_completados}")
            self.log(f"  Total KM:   {vehicle.km_percorridos:.1f} km")
            self.log(f"  Empty KM:   {vehicle.km_vazios:.1f} km ({empty_ratio:.1f}%)")
            self.log(f"  Cost:       €{vehicle.custo_total:.2f}")
            self.log(f"  CO₂:        {vehicle.co2_emitido:.0f} g")


# ========== FUNÇÃO PRINCIPAL ==========

def main():
    """Executa simulação de teste."""
    if not os.path.exists(VEHICLES_FILE):
        print("❌ Error: vehicles.json not found. Run setup first!")
        return
    
    with open(VEHICLES_FILE, 'r', encoding='utf-8') as f:
        vehicles_data = json.load(f)
    
    # Criar simulação
    sim = SimulationEngine(GRAPH_FILE, config_override={
        'duration_hours': 2,
        'time_step': 0.5,
        'requests_per_hour': 20
    })
    
    # Inicializar e executar
    sim.initialize_fleet(vehicles_data)
    sim.run(real_time=False)


if __name__ == '__main__':
    main()