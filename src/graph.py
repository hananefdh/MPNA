import os
import re
import matplotlib
matplotlib.use("Agg")   # IMPORTANT pour cluster sans interface graphique

import matplotlib.pyplot as plt

# ============================
# Configuration
# ============================
RESULTS_DIR = "logs3"

cores = []
bfs_times = []
sssp_times = []

# ============================
# Parser les fichiers
# ============================
for fname in sorted(os.listdir(RESULTS_DIR)):
    if fname.endswith(".log"):

        path = os.path.join(RESULTS_DIR, fname)

        # extraire nombre de coeurs depuis nom fichier
        match_core = re.search(r'run_(\d+)cores', fname)
        if not match_core:
            continue

        np_cores = int(match_core.group(1))

        with open(path, "r") as f:
            content = f.read()

        # extraire mean_time
        match_bfs = re.search(r'bfs\s+mean_time:\s*([\d\.]+)', content)
        match_sssp = re.search(r'sssp\s+mean_time:\s*([\d\.]+)', content)

        if match_bfs and match_sssp:
            cores.append(np_cores)
            bfs_times.append(float(match_bfs.group(1)))
            sssp_times.append(float(match_sssp.group(1)))

# Vérification
if len(cores) == 0:
    raise RuntimeError("Aucun résultat trouvé. Vérifie les noms fichiers ou regex.")

# Trier
cores, bfs_times, sssp_times = zip(*sorted(zip(cores, bfs_times, sssp_times)))

# ============================
# Calcul speedup et efficacité
# ============================
def compute_speedup(times):
    T1 = times[0]
    return [T1/t for t in times]

def compute_efficiency(speedup, cores):
    return [s/c for s,c in zip(speedup, cores)]

# BFS
bfs_speedup = compute_speedup(bfs_times)
bfs_eff = compute_efficiency(bfs_speedup, cores)

# SSSP
sssp_speedup = compute_speedup(sssp_times)
sssp_eff = compute_efficiency(sssp_speedup, cores)

# ============================
# Graphique Speedup
# ============================
plt.figure(figsize=(8,5))

plt.plot(cores, bfs_speedup, marker='o', label="BFS")
plt.plot(cores, sssp_speedup, marker='s', linestyle='--', label="SSSP")

# ligne idéale
plt.plot(cores, cores, linestyle=':', label="Speedup idéal")

plt.xscale("log", base=2)
plt.xticks(cores, cores)

plt.xlabel("Nombre de cœurs")
plt.ylabel("Speedup")
plt.title("Speedup Graph500")
plt.grid(True)
plt.legend()

plt.savefig("speedup_graph500_opt2.png", dpi=300, bbox_inches='tight')

# ============================
# Graphique Efficacité
# ============================
plt.figure(figsize=(8,5))

plt.plot(cores, bfs_eff, marker='o', label="BFS")
plt.plot(cores, sssp_eff, marker='s', linestyle='--', label="SSSP")

plt.axhline(y=1.0, linestyle=':', label="Efficacité idéale")

plt.xscale("log", base=2)
plt.xticks(cores, cores)

plt.xlabel("Nombre de cœurs")
plt.ylabel("Efficacité")
plt.title("Efficacité Graph500")
plt.ylim(0,1.05)
plt.grid(True)
plt.legend()

plt.savefig("efficacite_graph500_opt2.png", dpi=300, bbox_inches='tight')
