import json
from config import VEHICLES_FILE, METRICS_FILE, SIMULATION_STATE_FILE

class StatePersistence:
    
    def __init__(self, state):
        self.state = state

    def save(self):
        vehicles_data = [v.to_dict() for v in self.state.vehicles.values()]
        with open(VEHICLES_FILE, 'w', encoding='utf-8') as f:
            json.dump(vehicles_data, f, indent=2, ensure_ascii=False)

        self.state.save_to_file(SIMULATION_STATE_FILE)

        metrics = self.state.to_dict()['metrics']
        with open(METRICS_FILE, 'w', encoding='utf-8') as f:
            json.dump(metrics, f, indent=2, ensure_ascii=False)
