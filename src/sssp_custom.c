// sssp_custom.c - SSSP with pure MPI
#include "common.h"
#include "csr_reference.h"
#include "bitmap_reference.h"
#include <float.h>
#include <mpi.h>

extern oned_csr_graph g;
extern int64_t* column, *pred_glob, visited_size;
extern unsigned long * visited;
extern int mpi_rank, mpi_size;

#ifdef SSSP

#define SET_BIT(bm, v) do { bm[(v) >> 6] |= (1ULL << ((v) & 63)); } while (0)
#define TEST_BIT(bm, v) ((bm[(v) >> 6] & (1ULL << ((v) & 63))) != 0)

static unsigned long *active_bitmap = NULL;
static unsigned long *next_active_bitmap = NULL;

void run_sssp(int64_t root, int64_t* pred, float *dist) {
    pred_glob = pred;
    
    // Allouer bitmaps
    if (active_bitmap == NULL) {
        active_bitmap = xmalloc(visited_size * sizeof(unsigned long));
        next_active_bitmap = xmalloc(visited_size * sizeof(unsigned long));
    }
    
    memset(active_bitmap, 0, visited_size * sizeof(unsigned long));
    memset(next_active_bitmap, 0, visited_size * sizeof(unsigned long));
    
    // Setup root
    int root_pe = VERTEX_OWNER(root);
    int64_t root_local = VERTEX_LOCAL(root);
    
    if (root_pe == mpi_rank) {
        dist[root_local] = 0.0f;
        pred[root_local] = root;
        SET_BIT(active_bitmap, root_local);
    }
    
    MPI_Barrier(MPI_COMM_WORLD);
    
    int changed = 1;
    int iteration = 0;
    const int MAX_ITERATIONS = 1000;
    
    while (changed && iteration < MAX_ITERATIONS) {
        iteration++;
        int local_changed = 0;
        
        for (int64_t v = 0; v < g.nlocalverts; v++) {
            if (!TEST_BIT(active_bitmap, v)) continue;
            
            float v_dist = dist[v];
            if (v_dist < 0.0f) continue;
            
            int64_t row_start = g.rowstarts[v];
            int64_t row_end = g.rowstarts[v + 1];
            
            for (int64_t j = row_start; j < row_end; j++) {
                int64_t neighbor_global = COLUMN(j);
                int neighbor_pe = VERTEX_OWNER(neighbor_global);
                int64_t neighbor_local = VERTEX_LOCAL(neighbor_global);
                
                if (neighbor_pe == mpi_rank) {
                    float edge_weight = 1.0f;
                    float new_dist = v_dist + edge_weight;
                    float old_dist = dist[neighbor_local];
                    
                    if (old_dist < 0.0f || new_dist < old_dist) {
                        dist[neighbor_local] = new_dist;
                        pred[neighbor_local] = VERTEX_TO_GLOBAL(mpi_rank, v);
                        SET_BIT(next_active_bitmap, neighbor_local);
                        local_changed = 1;
                    }
                }
            }
        }
        
        MPI_Barrier(MPI_COMM_WORLD);
        
        int global_changed = local_changed;
        MPI_Allreduce(MPI_IN_PLACE, &global_changed, 1, MPI_INT, MPI_SUM, MPI_COMM_WORLD);
        changed = (global_changed > 0);
        
        unsigned long *temp = active_bitmap;
        active_bitmap = next_active_bitmap;
        next_active_bitmap = temp;
        memset(next_active_bitmap, 0, visited_size * sizeof(unsigned long));
    }
    
    MPI_Barrier(MPI_COMM_WORLD);
}

void clean_shortest(float* dist) {
    for (int i = 0; i < g.nlocalverts; i++) {
        dist[i] = -1.0f;
    }
}

#endif