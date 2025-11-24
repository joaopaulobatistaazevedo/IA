import json
from taxigreen.core.graph_search import Graph

class GraphLoader:
    @staticmethod
    def load(graph_file: str):
        with open(graph_file, 'r', encoding='utf-8') as f:
            data = json.load(f)

        nodes_list = data.get('nodes', [])
        edges_list = data.get('edges', [])

        nodes_dict = {node['id']: node for node in nodes_list}
        graph = Graph(nodes_dict, edges_list)

        return graph, nodes_dict
