#!/bin/bash
#SBATCH --job-name=G500_mq
#SBATCH --account=r250142
#SBATCH --partition=instant        # Assurez-vous que 'short' est le bon nom via sinfo
#SBATCH --constraint=x64cpu
#SBATCH --nodes=1
#SBATCH --ntasks=4
#SBATCH --cpus-per-task=1
#SBATCH --time=00:40:00          # 40 min suffisent largement pour -s 14
#SBATCH --mem=200G
#SBATCH --output=g500_mq_%j.out

# 1. Charger Spack et MPICH (au lieu du module système)
source ~/spack/share/spack/setup-env.sh
spack load mpich

# 2. Définir le chemin de MAQAO
MAQAO_PATH=/home/hananefdh/maqao.x86_64.2025.1.0/bin/maqao

# 3. Lancer MAQAO (Correction du nom de variable)
# Note: On utilise mpirun de Spack chargé juste au-dessus
$MAQAO_PATH oneview xp=report_custom -- mpirun -np 4 ./graph500_reference_bfs_sssp -s 14 -e 16