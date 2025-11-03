from models.vehicle import Vehicle

class Fleet:
    def __init__(self):
        self.veiculos: list[Vehicle] = []
        

    def adicionar(self, veiculo: Vehicle):
        """Adiciona um veículo à frota."""
        self.veiculos.append(veiculo)

    def remover(self, id: str)  -> None:
        """Remove um veículo com base no ID."""
        self.veiculos = [v for v in self.veiculos if v.id != id]

    def obter_disponiveis(self) -> list[Vehicle]:
        """Retorna a lista de veículos disponíveis."""
        return [v for v in self.veiculos if v.disponivel]

    def procurar_por_id(self, id: str) -> Vehicle | None:
        """Procura um veículo pelo ID."""
        for v in self.veiculos:
            if v.id == id:
                return v
        return None