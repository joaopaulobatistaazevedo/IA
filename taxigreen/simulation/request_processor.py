from core.vehicle_allocation import find_best_vehicle_for_request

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
                self.state,
                algorithm=self.config['search_algorithm']
            )

            if vehicle is None:
                self.reject(req, "No suitable vehicle")
                continue
            
            # Converter o caminho de IDs de nós para coordenadas lat/lon
            coords_plan = []
            full_path = plan['to_pickup'].path + plan['to_dest'].path[1:]  # evitar duplicação do nó de pickup
            for node_id in full_path:
                node = self.graph.nodes.get(node_id)
                if node:
                    coords_plan.append({'lat': node['lat'], 'lon': node['lon']})

            vehicle.route = coords_plan  # guarda rota para frontend
            vehicle.pedido_atribuido = req.id
            vehicle.estado = 'em_rota'
            req.status = 'assigned'
            req.veiculo_atribuido = vehicle.id

            # Atualizar rota "destacada" global (frontend pede /data/path.json sem params)
            self.state.active_path = coords_plan

            # Persistir estado (opcional / recomendado)
            try:
                from infraestructure.state_persistence import StatePersistence
                StatePersistence(self.state).save()
            except Exception as e:
                self.log(f"Warning: erro ao salvar estado após atribuição: {e}")

            yield req, vehicle, plan  # devolve para o route executor
            available.remove(vehicle)

    def reject(self, request, reason):
        self.log(f" {request.id} REJECTED - {reason}")
        request.status = "rejected"
        self.state.rejected_requests += 1
