"""
TaxiGreen - Motor de Simulação Automático
Executa simulação completa sem intervenção manual
Suporta múltiplos algoritmos de busca em grafo
"""

import json
import random
import time
from datetime import datetime, timedelta
from typing import List, Dict
import os

from config import *
from models.systemState import SystemState
from models.vehicle import VehicleState
from models.request import RequestState
from models.graph_search import Graph, find_best_vehicle_for_request, a_star


class SimulationEngine:
    """Motor de simulação que executa automaticamente"""
    
    def __init__(self, graph_file: str, config_override: dict = None):
        # Carregar grafo
        with open(graph_file, 'r', encoding='utf-8') as f:
            graph_data = json.load(f)
        
        nodes_list = graph_data.get('nodes', [])
        edges_list = graph_data.get('edges', [])
        
        # Converter nodes para dict
        self.nodes_dict = {n['id']: n for n in nodes_list}
        self.graph = Graph(self.nodes_dict, edges_list)
        
        # Estado do sistema
        self.state = SystemState()
        
        # Configurações
        self.config = {
            'duration_hours': 8,  # duração da simulação
            'start_hour': 8,  # hora de início (8h da manhã)
            'time_step': 1.0,  # passo de tempo em minutos
            'auto_generate_requests': True,
            'requests_per_hour': REQUESTS_PER_HOUR_BASE,
            'rush_hour_multiplier': RUSH_HOUR_MULTIPLIER,
            'search_algorithm': 'a_star',  # algoritmo padrão
        }
        if config_override:
            self.config.update(config_override)
        
        # Validar algoritmo
        valid_algorithms = ['a_star', 'uniformed_cost_search', 'bfs', 'dfs']
        if self.config['search_algorithm'] not in valid_algorithms:
            self.log(f"Warning: Invalid algorithm '{self.config['search_algorithm']}', using 'a_star'")
            self.config['search_algorithm'] = 'a_star'
        
        # Logger
        self.log_file = open(LOG_FILE, 'w', encoding='utf-8')
        self.log("=== TaxiGreen Simulation Started ===")
        self.log(f"Search Algorithm: {self.config['search_algorithm'].upper()}")
    
    def log(self, message: str):
        """Log com timestamp"""
        timestamp = f"[{datetime.now().strftime('%H:%M:%S')}]"
        log_msg = f"{timestamp} {message}"
        print(log_msg)
        if hasattr(self, 'log_file'):
            self.log_file.write(log_msg + '\n')
            self.log_file.flush()
    
    def initialize_fleet(self, vehicles_data: List[dict]):
        """Inicializa a frota de veículos"""
        self.log(f"Initializing fleet with {len(vehicles_data)} vehicles...")
        
        for v_data in vehicles_data:
            vehicle = VehicleState(
                id=v_data['id'],
                tipo=v_data['type'],
                node_atual=self.graph.closest_node_to_coords(v_data['lat'], v_data['lon']),
                lat=v_data['lat'],
                lon=v_data['lon'],
                autonomia=v_data.get('battery', 100.0) if v_data['type'] == 'EV' else 100.0,
                capacidade=v_data.get('capacity', 4),
                estado='idle'
            )
            self.state.vehicles[vehicle.id] = vehicle
            self.log(f"  ✓ {vehicle.id} ({vehicle.tipo}) at node {vehicle.node_atual}")
    
    def generate_random_request(self) -> RequestState:
        """Gera um pedido aleatório baseado em padrões realistas"""
        node_ids = list(self.nodes_dict.keys())
        
        # Selecionar origem e destino diferentes
        origem, destino = random.sample(node_ids, 2)
        
        # Probabilidades baseadas na hora
        is_rush = self.state.is_rush_hour()
        premium_prob = 0.15 if is_rush else 0.10
        urgent_prob = 0.08 if is_rush else 0.05
        eco_prob = 0.30  # 30% prefere veículos elétricos
        
        # Determinar prioridade
        if random.random() < urgent_prob:
            prioridade = 'urgent'
        elif random.random() < premium_prob:
            prioridade = 'premium'
        else:
            prioridade = 'normal'
        
        request = RequestState(
            id=f"R{self.state.total_requests + 1:04d}",
            origem=origem,
            destino=destino,
            passageiros=random.randint(1, 3),  # maioria são 1-2 passageiros
            timestamp=datetime.now(),
            prioridade=prioridade,
            preferencia_ambiental=random.random() < eco_prob,
            status='pending'
        )
        
        return request
    
    def process_pending_requests(self):
        """Processa todos os pedidos pendentes"""
        pending = self.state.get_pending_requests()
        available = self.state.get_available_vehicles()
        
        if not pending:
            return
        
        self.log(f"Processing {len(pending)} pending requests with {len(available)} available vehicles")
        
        for request in pending:
            if not available:
                self.log(f"  ✗ No vehicles available for {request.id}")
                request.status = 'rejected'
                self.state.rejected_requests += 1
                continue
            
            # Encontrar melhor veículo (usando algoritmo configurado)
            best_vehicle, plan = find_best_vehicle_for_request(
                available,
                request,
                self.graph,
                self.state.condicao_trafego,
                algorithm=self.config['search_algorithm']  # Passar algoritmo
            )
            
            if best_vehicle is None:
                self.log(f"  ✗ No suitable vehicle for {request.id}")
                request.status = 'rejected'
                self.state.rejected_requests += 1
                continue
            
            # Atribuir pedido
            self.assign_request_to_vehicle(request, best_vehicle, plan)
            available.remove(best_vehicle)  # remover dos disponíveis
    
    def assign_request_to_vehicle(self, request: RequestState, vehicle: VehicleState, plan: dict):
        """Atribui um pedido a um veículo e executa o plano"""
        self.log(f"  ✓ {request.id} assigned to {vehicle.id}")
        self.log(f"    Route: {vehicle.node_atual} -> {request.origem} -> {request.destino}")
        self.log(f"    Cost: €{plan['total_cost']:.2f}, Time: {plan['total_time']:.1f}min")
        
        request.status = 'assigned'
        request.veiculo_atribuido = vehicle.id
        request.custo_estimado = plan['total_cost']
        request.tempo_viagem = plan['total_time']
        
        vehicle.estado = 'em_rota'
        vehicle.pedido_atribuido = request.id
        vehicle.destino = request.origem
        
        # Executar movimento até pickup
        self.execute_movement(vehicle, plan['to_pickup'], is_empty=True)
        
        # Pegar passageiro
        vehicle.estado = 'com_passageiro'
        vehicle.passageiros_atuais = request.passageiros
        request.status = 'in_progress'
        
        # Executar movimento até destino
        self.execute_movement(vehicle, plan['to_dest'], is_empty=False)
        
        # Completar pedido
        self.complete_request(request, vehicle)
    
    def execute_movement(self, vehicle: VehicleState, result, is_empty: bool):
        """Executa um movimento ao longo de um caminho"""
        distance = result.distance
        travel_time = result.time
        cost = result.cost
        
        # Atualizar veículo
        vehicle.autonomia = result.battery_after
        vehicle.km_percorridos += distance
        if is_empty:
            vehicle.km_vazios += distance
        
        vehicle.tempo_operacao += travel_time
        vehicle.custo_total += cost
        
        # Calcular emissões
        if vehicle.tipo == 'ICE':
            vehicle.co2_emitido += distance * CO2_ICE
        
        # Mover para último nó do caminho
        if result.path:
            last_node = result.path[-1]
            vehicle.node_atual = last_node
            node_data = self.nodes_dict.get(last_node, {})
            vehicle.lat = node_data.get('lat', vehicle.lat)
            vehicle.lon = node_data.get('lon', vehicle.lon)
        
        # Avançar tempo de simulação
        self.state.tempo_atual += travel_time
    
    def complete_request(self, request: RequestState, vehicle: VehicleState):
        """Completa um pedido"""
        request.status = 'completed'
        request.tempo_viagem = self.state.tempo_atual - request.tempo_espera
        
        vehicle.estado = 'idle'
        vehicle.passageiros_atuais = 0
        vehicle.pedido_atribuido = None
        vehicle.destino = None
        vehicle.pedidos_completados += 1
        
        self.state.completed_requests += 1
        
        self.log(f"  ✓ {request.id} completed by {vehicle.id}")
    
    def check_vehicle_maintenance(self):
        """Verifica se veículos precisam de recarga/abastecimento"""
        for vehicle in self.state.vehicles.values():
            if vehicle.estado != 'idle':
                continue
            
            if vehicle.precisa_recarga():
                self.send_to_service_station(vehicle)
    
    def send_to_service_station(self, vehicle: VehicleState):
        """Envia veículo para estação de serviço (recarga/abastecimento)"""
        # Encontrar estação mais próxima
        closest_station = None
        closest_dist = float('inf')
        
        for node_id, node_data in self.nodes_dict.items():
            is_suitable = (vehicle.tipo == 'EV' and node_data.get('charger')) or \
                         (vehicle.tipo == 'ICE' and node_data.get('fuel'))
            
            if is_suitable:
                dist = self.graph.heuristic_euclidean(vehicle.node_atual, node_id)
                if dist < closest_dist:
                    closest_dist = dist
                    closest_station = node_id
        
        if closest_station:
            self.log(f"  ⚡ {vehicle.id} going to service station at node {closest_station}")
            
            # Mover até estação (usando algoritmo configurado)
            result = a_star(self.graph, vehicle.node_atual, closest_station, 
                           vehicle.tipo, vehicle.autonomia)
            
            if result:
                self.execute_movement(vehicle, result, is_empty=True)
                
                # Recarregar/abastecer
                vehicle.estado = 'a_carregar' if vehicle.tipo == 'EV' else 'a_abastecer'
                service_time = RECHARGE_TIME if vehicle.tipo == 'EV' else REFUEL_TIME
                vehicle.tempo_operacao += service_time
                self.state.tempo_atual += service_time
                
                vehicle.autonomia = MAX_BATTERY
                vehicle.estado = 'idle'
                
                self.log(f"  ✓ {vehicle.id} recharged/refueled")
    
    def update_traffic_conditions(self):
        """Atualiza condições de tráfego baseadas na hora"""
        hour = self.state.hora_dia
        
        if self.state.is_rush_hour():
            self.state.condicao_trafego = 'congestionado'
        elif 0 <= hour < 6 or 22 <= hour < 24:
            self.state.condicao_trafego = 'livre'
        else:
            self.state.condicao_trafego = 'moderado'
    
    def simulation_step(self):
        """Executa um passo de simulação"""
        # Atualizar hora do dia
        minutes_total = self.config['start_hour'] * 60 + self.state.tempo_atual
        self.state.hora_dia = int((minutes_total / 60) % 24)
        
        # Atualizar tráfego
        self.update_traffic_conditions()
        
        # Incrementar tempo de espera dos pedidos pendentes
        for req in self.state.get_pending_requests():
            req.tempo_espera += self.config['time_step']
        
        # Gerar novos pedidos
        if self.config['auto_generate_requests']:
            requests_this_step = self._calculate_requests_for_hour()
            for _ in range(requests_this_step):
                new_req = self.generate_random_request()
                self.state.requests[new_req.id] = new_req
                self.state.total_requests += 1
        
        # Processar pedidos pendentes
        self.process_pending_requests()
        
        # Verificar manutenção de veículos
        self.check_vehicle_maintenance()
        
        # Atualizar métricas
        self.state.update_metrics()
        
        # Salvar estado para visualização
        self.save_state_for_visualization()
    
    def _calculate_requests_for_hour(self) -> int:
        """Calcula quantos pedidos gerar neste step"""
        base_rate = self.config['requests_per_hour'] / 60  # por minuto
        
        if self.state.is_rush_hour():
            base_rate *= self.config['rush_hour_multiplier']
        
        # Probabilidade baseada no time_step
        probability = base_rate * self.config['time_step']
        
        # Usar distribuição de Poisson simplificada
        return 1 if random.random() < probability else 0
    
    def save_state_for_visualization(self):
        """Salva estado atual para a interface visualizar"""
        # Salvar veículos
        vehicles_data = [v.to_dict() for v in self.state.vehicles.values()]
        with open(VEHICLES_FILE, 'w', encoding='utf-8') as f:
            json.dump(vehicles_data, f, indent=2, ensure_ascii=False)
        
        # Salvar estado completo
        self.state.save_to_file(SIMULATION_STATE_FILE)
        
        # Salvar métricas (incluindo algoritmo usado)
        metrics = self.state.to_dict()['metrics']
        metrics['time'] = round(self.state.tempo_atual, 2)
        metrics['hour'] = self.state.hora_dia
        metrics['traffic'] = self.state.condicao_trafego
        metrics['algorithm'] = self.config['search_algorithm']  # Adicionar algoritmo
        
        with open(METRICS_FILE, 'w', encoding='utf-8') as f:
            json.dump(metrics, f, indent=2, ensure_ascii=False)
    
    def run(self, real_time: bool = False):
        """Executa a simulação completa"""
        duration_minutes = self.config['duration_hours'] * 60
        total_steps = int(duration_minutes / self.config['time_step'])
        
        self.log(f"Starting simulation: {self.config['duration_hours']}h ({total_steps} steps)")
        self.log(f"Fleet: {len(self.state.vehicles)} vehicles")
        self.log(f"Algorithm: {self.config['search_algorithm'].upper()}")
        self.log("-" * 60)
        
        start_time = time.time()
        
        for step in range(total_steps):
            self.simulation_step()
            
            # Log periódico
            if step % 30 == 0:  # cada 30 steps
                self.log(f"[Step {step}/{total_steps}] Time: {self.state.tempo_atual/60:.1f}h, "
                        f"Requests: {self.state.completed_requests}/{self.state.total_requests}, "
                        f"Occupancy: {self.state.fleet_occupancy:.1%}")
            
            # Delay para simulação em tempo real
            if real_time:
                time.sleep(self.config['time_step'] * 60 / SIMULATION_SPEED)
        
        # Relatório final
        elapsed = time.time() - start_time
        self.log("-" * 60)
        self.log("=== SIMULATION COMPLETED ===")
        self.log(f"Elapsed time: {elapsed:.1f}s")
        self.print_final_report()
        
        self.log_file.close()
    
    def print_final_report(self):
        """Imprime relatório final da simulação"""
        metrics = self.state.to_dict()['metrics']
        
        self.log("\n=== FINAL METRICS ===")
        self.log(f"Algorithm Used: {self.config['search_algorithm'].upper()}")
        self.log(f"\nTotal Requests: {metrics['total_requests']}")
        self.log(f"  Completed: {metrics['completed']} ({metrics['completed']/max(1,metrics['total_requests'])*100:.1f}%)")
        self.log(f"  Rejected: {metrics['rejected']} ({metrics['rejected']/max(1,metrics['total_requests'])*100:.1f}%)")
        self.log(f"\nOperational:")
        self.log(f"  Total KM: {metrics['total_km']:.1f} km")
        self.log(f"  Empty KM: {metrics['empty_km']:.1f} km ({metrics['empty_ratio']*100:.1f}%)")
        self.log(f"  Total Cost: €{metrics['total_cost']:.2f}")
        self.log(f"  CO2 Emissions: {metrics['total_co2']:.1f} g")
        self.log(f"\nPerformance:")
        self.log(f"  Avg Wait Time: {metrics['avg_wait']:.1f} min")
        self.log(f"  Fleet Occupancy: {metrics['occupancy']*100:.1f}%")
        
        # Estatísticas por veículo
        self.log(f"\n=== VEHICLE STATISTICS ===")
        for v in self.state.vehicles.values():
            self.log(f"{v.id} ({v.tipo}):")
            self.log(f"  Trips: {v.pedidos_completados}, KM: {v.km_percorridos:.1f}, "
                    f"Empty: {v.km_vazios:.1f}, Cost: €{v.custo_total:.2f}")


def main():
    """Função principal para executar simulação"""
    # Carregar configuração de veículos
    if not os.path.exists(VEHICLES_FILE):
        print("Error: vehicles.json not found. Run setup first!")
        return
    
    with open(VEHICLES_FILE, 'r', encoding='utf-8') as f:
        vehicles_data = json.load(f)
    
    # Criar simulação
    sim = SimulationEngine(GRAPH_FILE, config_override={
        'duration_hours': 0.1,  
        'time_step': 0.1,  # 30 segundos
        'requests_per_hour': 60,
        'search_algorithm': 'a_star'  
    })
    
    # Inicializar frota
    sim.initialize_fleet(vehicles_data)
    
    # Executar
    sim.run(real_time=False)


if __name__ == '__main__':
    main()