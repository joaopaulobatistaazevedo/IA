"""
TaxiGreen - Gerador de Relatórios
Responsável por formatação e impressão de relatórios
"""


class SimulationReporter:
    """
    Gerador de relatórios da simulação.
    
    Responsabilidades:
    - Formatar e imprimir relatórios
    - Calcular estatísticas
    - Apresentar métricas
    """
    
    def __init__(self, state):
        self.state = state
    
    def print_header(self, config, fleet_size, log_func):
        """Imprime cabeçalho."""
        log_func(f"\nStarting simulation")
        log_func(f"Duration: {config['duration_hours']}h")
        log_func(f"Fleet: {fleet_size} vehicles")
        log_func(f"Start: {config['start_hour']:02d}:00")
        log_func("=" * 60 + "\n")
    
    def print_progress(self, step, total, state, log_func):
        """Imprime progresso."""
        log_func(
            f"[Step {step}/{total}] "
            f"Time: {state.tempo_atual/60:.1f}h | "
            f"Requests: {state.completed_requests}/{state.total_requests} | "
            f"Occupancy: {state.fleet_occupancy:.1%}"
        )
    
    def print_footer(self, elapsed, log_func):
        """Imprime rodapé."""
        log_func("\n" + "=" * 60)
        log_func("SIMULATION COMPLETED")
        log_func(f"Elapsed: {elapsed:.1f}s")
        log_func("=" * 60)
    
    def print_final_report(self, log_func):
        """Imprime relatório final."""
        metrics = self.state.to_dict()['metrics']
        
        self._print_requests(metrics, log_func)
        self._print_operational(metrics, log_func)
        self._print_performance(metrics, log_func)
        self._print_vehicles(log_func)
    
    def _print_requests(self, m, log_func):
        """Imprime resumo de pedidos."""
        total = m['total_requests']
        completed = m['completed']
        rejected = m['rejected']
        
        log_func("\n" + "=" * 60)
        log_func("REQUESTS")
        log_func("=" * 60)
        log_func(f"Total:     {total}")
        log_func(f"Completed: {completed} ({completed/max(1,total)*100:.1f}%)")
        log_func(f"Rejected:  {rejected} ({rejected/max(1,total)*100:.1f}%)")
    
    def _print_operational(self, m, log_func):
        """Imprime métricas operacionais."""
        log_func("\n" + "=" * 60)
        log_func("OPERATIONAL")
        log_func("=" * 60)
        log_func(f"KM Total:  {m['total_km']:.1f}")
        log_func(f"KM Empty:  {m['empty_km']:.1f} ({m['empty_ratio']*100:.1f}%)")
        log_func(f"Cost:      €{m['total_cost']:.2f}")
        log_func(f"CO₂:       {m['total_co2']:.0f}g")
    
    def _print_performance(self, m, log_func):
        """Imprime desempenho."""
        log_func("\n" + "=" * 60)
        log_func("PERFORMANCE")
        log_func("=" * 60)
        log_func(f"Avg Wait:  {m['avg_wait']:.1f}min")
        log_func(f"Occupancy: {m['occupancy']*100:.1f}%")
    
    def _print_vehicles(self, log_func):
        """Imprime estatísticas por veículo."""
        log_func("\n" + "=" * 60)
        log_func("VEHICLES")
        log_func("=" * 60)
        
        for v in self.state.vehicles.values():
            ratio = v.km_vazios / max(1, v.km_percorridos) * 100
            log_func(f"\n{v.id} ({v.tipo})")
            log_func(f"  Trips: {v.pedidos_completados} | KM: {v.km_percorridos:.1f}")
            log_func(f"  Empty: {v.km_vazios:.1f} ({ratio:.1f}%) | €{v.custo_total:.2f}")
