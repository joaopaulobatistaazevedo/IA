import time
from datetime import datetime

from simulation.graph_loader import GraphLoader
from simulation.fleet_manager import FleetManager
from simulation.request_generator import RequestGenerator
from simulation.request_processor import RequestProcessor
from simulation.route_executor import RouteExecutor
from simulation.maintenance_manager import MaintenanceManager
from simulation.event_manager import EventManager
from infraestructure.state_persistence import StatePersistence
from simulation.report import Report
from simulation.event_manager import EventManager
from simulation.route_monitor import RouteMonitor

from core.systemState import SystemState
from config.config import *

class SimulationEngine:

    def __init__(self, graph_file, config_override=None):
        self.graph, self.nodes = GraphLoader.load(graph_file)
        self.state = SystemState()
        self._setup_config(config_override)
        self._setup_logging()

        self.generator = RequestGenerator(self.config, self.state, self.nodes)
        self.processor = RequestProcessor(self.config, self.state, self.graph, self.log)
        self.executor = RouteExecutor(self.graph, self.nodes, self.state, self.log)
        self.maintenance = MaintenanceManager(self.graph, self.nodes, self.state, self.log)
        self.event_manager = EventManager(self.graph, self.nodes, self.state, self.log)
        self.persistence = StatePersistence(self.state)
        self.report = Report(self.log, self.config, self.state)

        self.route_monitor = RouteMonitor(
            self.graph, self.nodes, self.state, 
            self.event_manager, self.log, self.config
        )


    def _setup_config(self, override):
        self.config = {
            'duration_hours': 8,
            'time_step': 1.0,
            'requests_per_hour': REQUESTS_PER_HOUR_BASE,
            'rush_hour_multiplier': RUSH_HOUR_MULTIPLIER,
            'search_algorithm': 'a_star',
        }
        if override:
            self.config.update(override)

    def _setup_logging(self):
        self.log_file = open(LOG_FILE, 'w', encoding='utf-8')
        self.log("=== TaxiGreen Started ===")

    def log(self, msg):
        t = datetime.now().strftime('%H:%M:%S')
        line = f"[{t}] {msg}"
        print(line)
        self.log_file.write(line + "\n")
        self.log_file.flush()

    # ------------------------------------------------------------

    def initialize_fleet(self, vehicles_data):
        self.fleet = FleetManager(self.graph, self.nodes, self.state, self.log)
        self.fleet.initialize_fleet(vehicles_data)

    def simulation_step(self):
        # Atualizar tempo e condição de tráfego
        self.state.tempo_atual += self.config['time_step']
        self.state.hora_dia = 8 + int(self.state.tempo_atual / 60) % 24
        self.state.a_chover = self.state.is_raining()

        # Atualizar condição de tráfego baseado na hora
        if self.state.is_rush_hour():
            if self.state.hora_dia in [8, 13, 18]:
                self.state.condicao_trafego = 'muito_congestionado'
            else:
                self.state.condicao_trafego = 'congestionado'
        else:
            self.state.condicao_trafego = 'moderado'

        # gerar pedidos
        n = self.generator.calculate_requests_for_step()
        for _ in range(n):
            req = self.generator.generate_random_request()
            self.state.requests[req.id] = req
            self.state.total_requests += 1

        # processar pedidos
        for req, vehicle, plan in self.processor.process_requests():
            self.executor.execute_assignment(req, vehicle, plan)

        # manutenção
        self.maintenance.check()

        failure_stats = self.maintenance.get_failure_stats()
        self.state.station_failures_count = failure_stats['total_failures']
        self.state.station_repairs_count = failure_stats['total_repairs']

        # gerir eventos de tráfego
        self.event_manager.check_events()
        
        # Atualizar estatísticas de eventos
        event_stats = self.event_manager.get_event_stats()
        self.state.total_accidents = event_stats['total_accidents']
        self.state.total_roadworks = event_stats['total_roadworks']

        self.route_monitor.check_vehicles_in_route()

        # guardar estado
        self.persistence.save()

    # ------------------------------------------------------------

    def run(self, real_time: bool = False):
        """
        Executa a simulação completa.

        Args:
            real_time: se True, simula em tempo real (com delays)
        """
        duration_minutes = self.config['duration_hours'] * 60
        total_steps = int(duration_minutes / self.config['time_step'])

        self.log(f"Starting simulation: {self.config['duration_hours']}h ({total_steps} steps)")
        self.log(f"Fleet: {len(self.state.vehicles)} vehicles")
        self.log(f"Algorithm: {self.config['search_algorithm'].upper()}")
        self.log("-" * 60)

        start_time = time.time()

        for step in range(total_steps):
            self.simulation_step()

            # imprimir progresso
            if step % 30 == 0:
                self._print_progress(step, total_steps)

            # simulação em tempo real
            if real_time:
                # cada step equivale a time_step minutos → convertemos para segundos
                time.sleep(self.config['time_step'] * 60 / SIMULATION_SPEED)

        elapsed = time.time() - start_time
        self._print_simulation_footer(elapsed)

        reroute_stats = self.route_monitor.get_stats()
        if reroute_stats['total_reroutes'] > 0:
            self.log("\n" + "="*80)
            self.log("ESTATISTICAS DE RECALCULAMENTO DE ROTAS")
            self.log("="*80)
            self.log(f"Total de verificacoes:  {reroute_stats['total_checks']}")
            self.log(f"Rotas recalculadas:     {reroute_stats['total_reroutes']}")
            self.log(f"  - Rotas melhoradas:   {reroute_stats['routes_improved']}")
            self.log(f"  - Rotas mantidas:     {reroute_stats['routes_kept']}")
            self.log(f"Taxa de rerouting:      {reroute_stats['reroute_rate']:.2f}%")
            self.log("="*80 + "\n")

        self.report.final_report()
        self.log_file.close()

    def _print_progress(self, step, total_steps):
        percent = (step / total_steps) * 100
        self.log(f"Progress: {percent:.1f}% ({step}/{total_steps})")

    def _print_simulation_footer(self, elapsed):
        self.log("-" * 60)
        self.log(f"Simulation completed in {elapsed:.2f} seconds")
        self.log(f"Total requests: {self.state.total_requests}")
        self.log("=== Simulation Finished ===")
        self.log("-" * 60)

