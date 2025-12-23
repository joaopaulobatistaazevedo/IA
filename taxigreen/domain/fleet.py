import json
import os

def adicionar_veiculo():
    """Adiciona novo veículo à frota"""
    from config.config import VEHICLES_FILE

    print("\n=== Adicionar Veículo ===")

    if not os.path.exists(VEHICLES_FILE):
        print(" Erro: Execute o Setup primeiro!")
        return

    with open(VEHICLES_FILE, 'r', encoding='utf-8') as f:
        vehicles = json.load(f)

    try:
        tipo = input("Tipo (EV/ICE): ").upper()
        if tipo not in ['EV', 'ICE']:
            print("Tipo inválido!")
            return

        lat = float(input("Latitude: "))
        lon = float(input("Longitude: "))
        capacity = int(input("Capacidade [4]: ") or "4")

        # Gerar ID automático
        count = sum(1 for v in vehicles if v['type'] == tipo)
        veh_id = f"{tipo}{count + 1:02d}"

        new_vehicle = {
            "id": veh_id,
            "type": tipo,
            "lat": lat,
            "lon": lon,
            "battery": 100.0,
            "state": "idle",
            "capacity": capacity
        }

        vehicles.append(new_vehicle)

        with open(VEHICLES_FILE, 'w', encoding='utf-8') as f:
            json.dump(vehicles, f, indent=2, ensure_ascii=False)

        print(f"\n Veículo {veh_id} adicionado com sucesso!")

    except ValueError:
        print(" Valores inválidos!")


def listar_veiculos():
    """Lista todos os veículos da frota"""
    from config.config import VEHICLES_FILE

    print("\n=== Frota de Veículos ===")

    if not os.path.exists(VEHICLES_FILE):
        print(" Nenhum veículo registado. Execute o Setup primeiro!")
        return

    with open(VEHICLES_FILE, 'r', encoding='utf-8') as f:
        vehicles = json.load(f)

    if not vehicles:
        print("Frota vazia.")
        return

    print(f"\nTotal: {len(vehicles)} veículos\n")

    for v in vehicles:
        print(f"{'='*50}")
        print(f"ID:        {v.get('id')}")
        print(f"Tipo:      {v.get('type')}")
        print(f"Posição:   ({v.get('lat'):.4f}, {v.get('lon'):.4f})")
        print(f"Estado:    {v.get('state', 'idle')}")
        print(f"Capacidade: {v.get('capacity', 4)} passageiros")

        if v.get('type') == 'EV':
            battery = v.get('battery', 100)
            print(f"Bateria:   {battery:.1f}%", end='')
            if battery < 25:
                print("   BAIXA")
            elif battery < 50:
                print(" recarregar ")
            else:
                print(" ok")
        else:
            # Para veículos ICE, mostrar combustível (se existir)
            fuel = v.get('battery')
            if fuel is not None:
                print(f"Combustível: {fuel:.1f}%")
            else:
                print(f"Combustível: N/A")

        if 'stats' in v:
            stats = v['stats']
            print(f"\nEstatísticas:")
            print(f"  KM total:   {stats.get('km_total', 0):.1f}")
            print(f"  KM vazios:  {stats.get('km_empty', 0):.1f}")
            print(f"  Viagens:    {stats.get('requests', 0)}")
            print(f"  Custo:      {stats.get('cost', 0):.2f} €")
            print(f"  CO₂:        {stats.get('co2', 0):.1f}g")

    print(f"\n{'='*50}\n")
    input("Pressione ENTER para continuar...")
