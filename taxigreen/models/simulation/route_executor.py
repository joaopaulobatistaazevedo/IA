from config import CO2_ICE

class RouteExecutor:

    def __init__(self, graph, nodes_dict, state, log_fn):
        self.graph = graph
        self.nodes = nodes_dict
        self.state = state
        self.log = log_fn

    def execute_assignment(self, req, vehicle, plan):
        self.log(f"  ✓ {req.id} → {vehicle.id}")

        req.status = 'assigned'
        req.veiculo_atribuido = vehicle.id
        vehicle.estado = 'em_rota'
        vehicle.pedido_atribuido = req.id

        # To pickup
        self._execute_segment(vehicle, plan['to_pickup'], empty=True)

        # Pickup
        vehicle.estado = 'com_passageiro'
        req.status = 'in_progress'

        # To destination
        self._execute_segment(vehicle, plan['to_dest'], empty=False)

        # Finish
        self._finish(req, vehicle)

    def _execute_segment(self, vehicle, result, empty):
        vehicle.autonomia = result.battery_after
        vehicle.km_percorridos += result.distance
        if empty:
            vehicle.km_vazios += result.distance

        if vehicle.tipo == 'ICE':
            vehicle.co2_emitido += result.distance * CO2_ICE

        # Update position
        last = result.path[-1]
        vehicle.node_atual = last
        node = self.nodes[last]
        vehicle.lat = node.get('lat', vehicle.lat)
        vehicle.lon = node.get('lon', vehicle.lon)

        self.state.tempo_atual += result.time

    def _finish(self, req, vehicle):
        req.status = "completed"
        vehicle.estado = 'idle'
        vehicle.passageiros_atuais = 0
        vehicle.pedido_atribuido = None
        vehicle.pedidos_completados += 1
        self.state.completed_requests += 1

        self.log(f"  ✓ {req.id} COMPLETED")
