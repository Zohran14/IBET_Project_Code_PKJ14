import matplotlib.pyplot as plt
import networkx as nx
import pandas as pd
from pathlib import Path

levels = ["Control", "Caffeine"]
transfer_dirs = ["Transfer0", "Transfer1", "Transfer2"]
base_path = "./NetworkAnalysisData"

full_results = []
for level in levels:
    for transfer in transfer_dirs:
        path = Path(base_path + "/" + level + "/" + transfer)
        results_list_2 = []
        for d in path.iterdir():
            if not d.is_dir():
                continue
            full_info_path = str(d.resolve()) + "/EnhancedResults.csv"
            data = pd.read_csv(full_info_path)
            data = data.iloc[:, 1:]
            data["Transfer #"] = transfer[8:]
            data["Slime Mold #"] = d.name[9:]
            data["Label"] = level
            full_results.append(data)

combined_full_results = pd.concat(full_results, ignore_index=True)
combined_full_results.to_csv("./FullResults.csv", index=False)

avg_results = []
for level in levels:
    for transfer in transfer_dirs:
        path = Path(base_path + "/" + level + "/" + transfer)
        results_list_2 = []
        full_avg_path = str(path.resolve()) + "/AverageResults.csv"
        df = pd.read_csv(full_avg_path)
        df = df.iloc[:, 1:]
        df["Transfer #"] = transfer[8:]
        df["Label"] = level
        avg_results.append(df)
combined_avg_results = pd.concat(avg_results, ignore_index=True)
combined_avg_results.to_csv("./AvgResults.csv", index=False)
