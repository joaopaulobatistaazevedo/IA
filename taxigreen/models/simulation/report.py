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
