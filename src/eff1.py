import os
import re
import matplotlib
matplotlib.use("Agg") # Indispensable pour ROMEO
import matplotlib.pyplot as plt

# ============================
# Configuration
# ============================
RESULTS_DIR = "logs3"
output_file = "efficacite_TB2.png"

cores = []
bfs_times = []

# Vérification du dossier
if not os.path.exists(RESULTS_DIR):
    print(f"Erreur : Le dossier '{RESULTS_DIR}' est introuvable.")
    exit(1)

# ============================
# Parsing des logs
# ============================
print("Lecture des fichiers de logs...")
for fname in sorted(os.listdir(RESULTS_DIR)):
    if fname.endswith(".log"):
        path = os.path.join(RESULTS_DIR, fname)

        # Extraction du nombre de coeurs depuis le nom du fichier (ex: run_4cores.log)
        match_core = re.search(r'(\d+)cores', fname)
        if not match_core:
            continue
        np_cores = int(match_core.group(1))

        with open(path, "r") as f:
            content = f.read()

        # Regex adaptée à tes logs réels (prend en compte l'espace après 'bfs')
        match_bfs = re.search(r'bfs\s+mean_time:\s+([\d\.]+)', content)

        if match_bfs:
            cores.append(np_cores)
            bfs_times.append(float(match_bfs.group(1)))
            print(f" -> Trouvé : {np_cores} coeurs | Time: {match_bfs.group(1)}s")

if not cores:
    raise RuntimeError("Aucune donnée trouvée. Vérifie que tes fichiers s'appellent bien 'Xcores.log'.")

# Trier les données par nombre de coeurs
sorted_results = sorted(zip(cores, bfs_times))
cores, bfs_times = zip(*sorted_results)

# ============================
# Calcul de l'Efficacité
# ============================
# Efficacité = T1 / (N * Tn)
t1 = bfs_times[0]
efficiency = [(t1 / (n * tn)) for n, tn in zip(cores, bfs_times)]

# ============================
# Génération du Graphique
# ============================
plt.figure(figsize=(10, 6))

# Courbe d'efficacité
plt.plot(cores, efficiency, marker='o', linestyle='-', color='#2c3e50', linewidth=2, label="BFS Custom")

# Ligne d'efficacité idéale (1.0)
plt.axhline(y=1.0, color='r', linestyle='--', label="Efficacité Idéale (100%)")

# Mise en forme
plt.title("Efficacité Parallèle du BFS Custom (Scale 20)", fontsize=14)
plt.xlabel("Nombre de cœurs (MPI Ranks)", fontsize=12)
plt.ylabel("Efficacité (T1 / (N * Tn))", fontsize=12)
plt.xticks(cores) # Affiche chaque nombre de coeurs utilisé
plt.ylim(0, 1.1)
plt.grid(True, linestyle=':', alpha=0.6)
plt.legend()

# Sauvegarde
plt.savefig(output_file, dpi=300, bbox_inches='tight')
print(f"\nSuccès ! Graphique sauvegardé sous : {output_file}")