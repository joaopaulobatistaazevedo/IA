class Location:
    def __init__(self, id, nome, tipo="zona", x=None, y=None):
    
        self.id = id
        self.nome = nome
        self.tipo = tipo  # zona normal, posto de recarga, posto de combustível.
        self.x = x
        self.y = y
        self.vizinhos = {}  # dicionário: {id_local_vizinho: distancia}