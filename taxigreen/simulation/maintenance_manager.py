from taxigreen.core.graph_search import a_star
from taxigreen.config.config import MAX_BATTERY

class MaintenanceManager:

    def __init__(self, graph, nodes_dict, state, log_fn):
        self.graph = graph
        self.nodes = nodes_dict
        self.state = state
        self.log = log_fn

    def check(self):
        for v in self.state.vehicles.values():
            if v.estado == 'idle' and v.precisa_recarga():
                self._send_to_station(v)

    def _send_to_station(self, vehicle):
        station = self._nearest_station(vehicle)
        if not station:
            return

        route = a_star(
            self.graph, vehicle.node_atual, station,
            vehicle.tipo, vehicle.autonomia
        )

        if route:
            vehicle.estado = "service"
            vehicle.autonomia = MAX_BATTERY
            vehicle.estado = 'idle'
            self.log(f"  ✓ {vehicle.id} serviced")

    def _nearest_station(self, vehicle):
        best = None
        best_dist = 999999

        for nid, n in self.nodes.items():
            ok = (vehicle.tipo == 'EV' and n.get('charger')) or \
                 (vehicle.tipo == 'ICE' and n.get('fuel'))
            if ok:
                d = self.graph.heuristic_euclidean(vehicle.node_atual, nid)
                if d < best_dist:
                    best_dist = d
                    best = nid
        return best
    
    def precisa_recarga(self, vehicle) -> bool:
        from taxigreen.config.config import BATTERY_LOW_THRESHOLD, FUEL_LOW_THRESHOLD
        if vehicle.tipo == 'EV':
            return vehicle.autonomia < BATTERY_LOW_THRESHOLD
        else:
            return vehicle.autonomia < FUEL_LOW_THRESHOLD
