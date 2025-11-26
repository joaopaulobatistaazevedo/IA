class Report:

    def __init__(self, log_fn, config, state):
        self.log = log_fn
        self.config = config
        self.state = state

    def final_report(self):
        metrics = self.state.to_dict()['metrics']

        self.log("\n=== FINAL METRICS ===")
        self.log(f"Algorithm Used: {self.config['search_algorithm'].upper()}")
        self.log(f"Total Requests: {metrics['total_requests']}")
        self.log(f"Completed: {metrics['completed']}")
        self.log(f"Rejected: {metrics['rejected']}")
        self.log(f"Total KM: {metrics['total_km']:.1f}")
        self.log(f"Empty KM: {metrics['empty_km']:.1f}")
        self.log(f"CO2 Emissions: {metrics['total_co2']:.1f}")
                # Estatísticas de estações
        failure_stats = self.state.__dict__
        if 'station_failures_count' in failure_stats:
            self.log(f"Station Failures: {failure_stats['station_failures_count']}")
            self.log(f"Station Repairs: {failure_stats['station_repairs_count']}")
        
        # Estatísticas de eventos de tráfego
        if hasattr(self.state, 'total_accidents'):
            self.log(f"Traffic Accidents: {self.state.total_accidents}")
        if hasattr(self.state, 'total_roadworks'):
            self.log(f"Roadworks: {self.state.total_roadworks}")
