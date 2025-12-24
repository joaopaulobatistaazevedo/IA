import json
from config.config import VEHICLES_FILE, METRICS_FILE, SIMULATION_STATE_FILE, PATH_FILE

class StatePersistence:
    
    def __init__(self, state):
        self.state = state

    def save(self):
        # Guardar veículos 
        vehicles_data = [v.to_dict() for v in self.state.vehicles.values()]
        with open(VEHICLES_FILE, 'w', encoding='utf-8') as f:
            json.dump(vehicles_data, f, indent=2, ensure_ascii=False)

        try:
            with open(PATH_FILE, 'w', encoding='utf-8') as f:
                json.dump(self.state.active_path, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Warning: não foi possível gravar PATH_FILE: {e}")

        # Guardar estado detalhado 
        self.state.save_to_file(SIMULATION_STATE_FILE)

        # Guardar métricas
        metrics = self.state.to_dict()['metrics']
        with open(METRICS_FILE, 'w', encoding='utf-8') as f:
            json.dump(metrics, f, indent=2, ensure_ascii=False)