from taxigreen.domain.vehicle import VehicleState

class FleetManager:

    def __init__(self, graph, nodes_dict, state, log_fn):
        self.graph = graph
        self.nodes = nodes_dict
        self.state = state
        self.log = log_fn

    def initialize_fleet(self, vehicles_data):
        self.log(f"\nInitializing fleet: {len(vehicles_data)} vehicles")
        self.log("-" * 60)

        for data in vehicles_data:
            v = self._create_vehicle_from_data(data)
            self.state.vehicles[v.id] = v
            self.log(f"  ✓ {v.id} ({v.tipo}) - Node {v.node_atual}")

        self.log("-" * 60)

    def _create_vehicle_from_data(self, data):
        return VehicleState(
            id=data['id'],
            tipo=data['type'],
            node_atual=self.graph.closest_node_to_coords(data['lat'], data['lon']),
            lat=data['lat'],
            lon=data['lon'],
            autonomia=data.get('battery', 100.0) if data['type'] == 'EV' else 100.0,
            capacidade=data.get('capacity', 4),
            estado='idle'
        )
