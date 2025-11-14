from models.graph_search import find_best_vehicle_for_request

class RequestProcessor:

    def __init__(self, config, state, graph, log_fn):
        self.config = config
        self.state = state
        self.graph = graph
        self.log = log_fn

    def process_requests(self):
        pending = self.state.get_pending_requests()
        available = self.state.get_available_vehicles()

        if not pending:
            return

        self.log(f"\nProcessing {len(pending)} requests | {len(available)} vehicles available")

        for req in pending:
            if not available:
                self.reject(req, "No vehicles available")
                continue

            vehicle, plan = find_best_vehicle_for_request(
                available,
                req,
                self.graph,
                self.state.condicao_trafego,
                algorithm=self.config['search_algorithm']
            )

            if vehicle is None:
                self.reject(req, "No suitable vehicle")
                continue

            yield req, vehicle, plan  # devolve para o route executor
            available.remove(vehicle)

    def reject(self, request, reason):
        self.log(f" {request.id} REJECTED - {reason}")
        request.status = "rejected"
        self.state.rejected_requests += 1
