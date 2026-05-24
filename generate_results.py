import matplotlib.pyplot as plt
import networkx as nx
import pandas as pd
from pathlib import Path
import numpy as np
levels = ["Control", "Caffeine"]
transfer_dirs = ["Transfer0", "Transfer1", "Transfer2"]
# transfer_dirs = ["Transfer2"]
base_path = "./NetworkAnalysisData"
graph_list = []
def calc_global_efficiency(G: nx.Graph):
    num_nodes = G.number_of_nodes()
    total = 0
    for i in G.nodes():
        for j in G.nodes():
            if i != j:
                shortest_distance = nx.shortest_path_length(G, source=i, target=j, weight='weight')
                total += (1/shortest_distance)
    return (1/((num_nodes) * (num_nodes - 1))) * (total)
def calc_distance(p1, p2):
    return np.sqrt(np.square(p1[0] - p2[0]) + np.square(p1[1] - p2[1]))
def calc_avg_tortuosity(G : nx.Graph):
    total_tortuosity= 0
    total_pairs = 0
    nodes = G.nodes()
    for start in nodes:
        for end in nodes:
            if start == end:
                continue
            path_dist = nx.shortest_path_length(G, source=start, target=end, weight='weight')
            actual_dist = calc_distance(start, end)
            total_tortuosity += path_dist / actual_dist
            total_pairs+=1
    return total_tortuosity / total_pairs
def calc_network_density(G: nx.Graph):
    return nx.density(G)    

for level in levels:
    for transfer in transfer_dirs:
        path = Path(base_path + "/" + level + "/" + transfer)
        i = 0
        sum_data = None
        sum_dict_items = {}
        for d in path.iterdir():
            if not d.is_dir():
                continue
            full_branch_path = str(d.resolve()) + "/BranchInformation.csv"
            results_path = str(d.resolve()) + "/Results.csv"
            print(full_branch_path)
            results = pd.read_csv(results_path)
            if sum_data is None:
                sum_data = results
            else:
                sum_data += results
            i = i+1
            data = pd.read_csv(full_branch_path)
            G = nx.Graph()
            for _, row in data.iterrows():
                point1 = (row["V1 x"], row["V1 y"])
                point2 = (row["V2 x"], row["V2 y"])

                G.add_edge(
                    point1,
                    point2,
                    weight=row["Branch length"]
                )
            G.remove_edges_from(nx.selfloop_edges(G)) 
            if "Average Global Efficiency" not in sum_dict_items:
                sum_dict_items["Average Global Efficiency"] = 0
            if "Average Tortuosity" not in sum_dict_items:
                sum_dict_items["Average Tortuosity"] = 0
            if "Average Network Density" not in sum_dict_items:
                sum_dict_items["Average Network Density"] = 0
            if "Average Total Length" not in sum_dict_items:
                sum_dict_items["Average Total Length"] = 0
            
            global_efficiency = calc_global_efficiency(G) 
            sum_dict_items["Average Global Efficiency"] += global_efficiency 
            tortuosity = calc_avg_tortuosity(G)
            sum_dict_items["Average Tortuosity"] += tortuosity
            network_density = calc_network_density(G)
            sum_dict_items["Average Network Density"] += network_density
            total_length = results["# Branches"].item() * (results["Average Branch Length"].item())
            sum_dict_items["Average Total Length"] += total_length

            new_df = results.copy()
            new_df['Global Efficiency'] = global_efficiency
            new_df['Tortuosity'] = tortuosity
            new_df['Network Density'] = network_density
            new_df['Total Length'] = total_length
            
            new_df.to_csv(str(d.resolve()) + "/EnhancedResults.csv", index=False)
            # pos = {node: node for node in G.nodes()}
            # plt.figure(figsize=(8, 8))
            # nx.draw(
            #     G, 
            #     pos=pos, 
            #     with_labels=False, 
            #     node_color='skyblue', 
            #     node_size=5, 
            #     width=1.5    
            # )
            # plt.gca().invert_yaxis()
            # plt.axis('equal')
            # plt.show()
        if i > 0 and sum_data is not None:
            avg_data = sum_data / i
            for key, value in sum_dict_items.items():
                avg_data[key] = value / i
            avg_data["# Slime Mold cross"] = i
            avg_data.to_csv(str(path.resolve()) + "/AverageResults.csv", index=False)
