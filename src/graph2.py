import os
import re
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

RESULTS_DIR = "logs3" # Assure-toi que ce dossier existe et contient tes .log

cores = []
bfs_times = []

# Création du dossier si besoin pour le test
if not os.path.exists(RESULTS_DIR):
    print(f"Erreur : Le dossier {RESULTS_DIR} n'existe pas.")
    exit(1)

for fname in sorted(os.listdir(RESULTS_DIR)):
    if fname.endswith(".log"):
        path = os.path.join(RESULTS_DIR, fname)
        
        # On essaie d'extraire le nombre de coeurs, sinon on met 1 par défaut pour le test
        match_core = re.search(r'(\d+)cores', fname)
        np_cores = int(match_core.group(1)) if match_core else 1

        with open(path, "r") as f:
            content = f.read()

        # Regex adaptée à tes logs réels : "bfs  mean_time: 0.322662"
        # Note l'espace double après 'bfs'
        match_bfs = re.search(r'bfs\s+mean_time:\s+([\d\.]+)', content)

        if match_bfs:
            cores.append(np_cores)
            bfs_times.append(float(match_bfs.group(1)))
            print(f"Fichier {fname} lu : {np_cores} coeurs, Time: {match_bfs.group(1)}")

if len(cores) == 0:
    print("Contenu du dossier :", os.listdir(RESULTS_DIR))
    raise RuntimeError("Aucune donnée BFS trouvée dans les fichiers .log")

# On trie les résultats par nombre de coeurs
sorted_data = sorted(zip(cores, bfs_times))
cores, bfs_times = zip(*sorted_data)

# Calcul Speedup (T1 / Tn)
t1 = bfs_times[0]
speedup = [t1 / t for t in bfs_times]

# Graphique
plt.figure(figsize=(8,5))
plt.plot(cores, speedup, marker='o', label="BFS Réel")
plt.plot(cores, cores, linestyle='--', color='red', label="Idéal (Linéaire)")
plt.xlabel("Nombre de cœurs")
plt.ylabel("Speedup")
plt.title("Speedup BFS - Graph500")
plt.legend()
plt.grid(True)
plt.savefig("speedup_TB2.png")
print("Graphique généré : speedup_TB2.png")