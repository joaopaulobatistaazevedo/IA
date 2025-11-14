"""
TaxiGreen - Motor Principal de Simulação
Orquestra todos os componentes do sistema
"""

import json
import time
from datetime import datetime


from config import *
from models.systemState import SystemState
from models.graph_search import Graph
from models.simulation.request_manager import RequestManager
from models.simulation.fleet_manager import FleetManager
from models.simulation.route_executor import RouteExecutor
from models.simulation.report import SimulationReporter


class SimulationEngine:
    """
    Motor principal que coordena toda a simulação.
    
    Responsabilidades:
    - Carregar configuração e grafo
    - Coordenar managers (Request, Fleet, Route)
    - Controlar fluxo temporal
    - Persistir estado
    """
    
    def __init__(self, graph_file: str, config_override: dict = None):
        self.graph = self._load_graph(graph_file)
        self.state = SystemState()
        self.config = self._setup_config(config_override)
        
        # Inicializar managers
        self.request_manager = RequestManager(self.graph, self.state, self.config)
        self.fleet_manager = FleetManager(self.graph, self.state)
        self.route_executor = RouteExecutor(self.graph, self.state)
        self.reporter = SimulationReporter(self.state)
        
        self.log_file = open(LOG_FILE, 'w', encoding='utf-8')
        self.log("=" * 60)
        self.log("TaxiGreen Simulation Engine v2.0")
        self.log("=" * 60)
    
    def _load_graph(self, graph_file: str) -> Graph:
        """Carrega grafo da cidade."""
        with open(graph_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        nodes = {n['id']: n for n in data.get('nodes', [])}
        edges = data.get('edges', [])
        
        return Graph(nodes, edges)
    
    def _setup_config(self, override: dict = None) -> dict:
        """Configura parâmetros da simulação."""
        config = {
            'duration_hours': 8,
            'start_hour': 8,
            'time_step': 1.0,
            'auto_generate_requests': True,
            'requests_per_hour': REQUESTS_PER_HOUR_BASE,
            'rush_hour_multiplier': RUSH_HOUR_MULTIPLIER,
        }
        if override:
            config.update(override)
        return config
    
    def log(self, message: str):
        """Regista mensagem com timestamp."""
        timestamp = datetime.now().strftime('%H:%M:%S')
        log_msg = f"[{timestamp}] {message}"
        print(log_msg)
        if hasattr(self, 'log_file'):
            self.log_file.write(log_msg + '\n')
            self.log_file.flush()
    
    def initialize_fleet(self, vehicles_data: list):
        """Inicializa frota através do FleetManager."""
        self.fleet_manager.initialize_fleet(vehicles_data, self.log)
    
    def simulation_step(self):
        """Executa um passo completo da simulação."""
        # 1. Atualizar tempo e condições
        self._update_time_and_traffic()
        
        # 2. Processar pedidos
        self.request_manager.increment_waiting_times(self.config['time_step'])
        self.request_manager.generate_new_requests()
        self.request_manager.process_pending_requests(
            self.fleet_manager,
            self.route_executor,
            self.log
        )
        
        # 3. Manutenção de veículos
        self.fleet_manager.check_maintenance(self.route_executor, self.log)
        
        # 4. Atualizar e persistir
        self.state.update_metrics()
        self._save_state()
    
    def _update_time_and_traffic(self):
        """Atualiza hora do dia e condições de tráfego."""
        minutes_total = self.config['start_hour'] * 60 + self.state.tempo_atual
        self.state.hora_dia = int((minutes_total / 60) % 24)
        
        hour = self.state.hora_dia
        if self.state.is_rush_hour():
            self.state.condicao_trafego = 'congestionado'
        elif 0 <= hour < 6 or 22 <= hour < 24:
            self.state.condicao_trafego = 'livre'
        else:
            self.state.condicao_trafego = 'moderado'
    
    def _save_state(self):
        """Persiste estado atual."""
        # Veículos
        vehicles = [v.to_dict() for v in self.state.vehicles.values()]
        with open(VEHICLES_FILE, 'w', encoding='utf-8') as f:
            json.dump(vehicles, f, indent=2, ensure_ascii=False)
        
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
    
    def run(self, real_time: bool = False):
        """Executa simulação completa."""
        duration_min = self.config['duration_hours'] * 60
        total_steps = int(duration_min / self.config['time_step'])
        
        self.reporter.print_header(self.config, len(self.state.vehicles), self.log)
        
        start_time = time.time()
        
        for step in range(total_steps):
            self.simulation_step()
            
            if step % 30 == 0:
                self.reporter.print_progress(step, total_steps, self.state, self.log)
            
            if real_time:
                time.sleep(self.config['time_step'] * 60 / SIMULATION_SPEED)
        
        elapsed = time.time() - start_time
        self.reporter.print_footer(elapsed, self.log)
        self.reporter.print_final_report(self.log)
        
        self.log_file.close()