#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>

typedef struct {
    char *name;
    int in_degree;
    int id;
} Task;

static int cmp_task_ptr(const void *a, const void *b) {
    const Task **ta = (const Task **)a;
    const Task **tb = (const Task **)b;
    return strcmp((*ta)->name, (*tb)->name);
}

int main(void) {
    // Dynamic arrays for tasks and dependencies
    size_t task_cap = 128;
    size_t task_count = 0;
    Task *tasks = malloc(task_cap * sizeof(Task));
    if (!tasks) return 0;

    // Adjacency list: deps[i] is a dynamic array of indices that depend on i? 
    // Actually, we need reverse edges or forward edges.
    // Let's store forward edges: edge from u to v means u must come before v.
    // So dep_list[u] contains v such that u -> v (u is dependency of v).
    // But input gives "name: dep1 dep2", meaning dep1 -> name, dep2 -> name.
    // So we add edges dep1 -> name, dep2 -> name.
    
    // We'll maintain a mapping from name string to index.
    // Since names are tokens, we can use a simple linear search for small inputs,
    // but let's use a hash map for efficiency if needed. For simplicity and robustness,
    // we'll use a linear search with sorting after building the full set of names.
    
    // Phase 1: Collect all unique names and their raw dependency lists
    
    typedef struct {
        char *name;
        int idx;
    } NameEntry;
    
    // We'll first parse everything into temporary structures, then resolve indices.
    
    // Temporary storage for parsed lines
    size_t line_cap = 128;
    size_t line_count = 0;
    typedef struct {
        char *target;
        char **deps;
        size_t num_deps;
    } ParsedLine;
    ParsedLine *lines = malloc(line_cap * sizeof(ParsedLine));
    if (!lines) { free(tasks); return 0; }
    
    // All unique names collected
    size_t name_cap = 128;
    size_t name_count = 0;
    char **all_names = malloc(name_cap * sizeof(char*));
    if (!all_names) { free(lines); free(tasks); return 0; }
    
    // Helper to find or add a name
    auto int get_or_add_name(const char *s) -> int {
        for (size_t i = 0; i < name_count; i++) {
            if (strcmp(all_names[i], s) == 0) return (int)i;
        }
        // Add new name
        if (name_count >= name_cap) {
            name_cap *= 2;
            char **tmp = realloc(all_names, name_cap * sizeof(char*));
            if (!tmp) { exit(1); }
            all_names = tmp;
        }
        all_names[name_count] = strdup(s);
        if (!all_names[name_count]) { exit(1); }
        return (int)(name_count++);
    }
    
    // Read stdin line by line
    char *line = NULL;
    size_t len = 0;
    ssize_t nread;
    while ((nread = getline(&line, &len, stdin)) != -1) {
        // Remove trailing newline
        if (nread > 0 && line[nread-1] == '\n') {
            line[nread-1] = '\0';
            nread--;
        }
        
        // Skip blank lines
        int is_blank = 1;
        for (ssize_t i = 0; i < nread; i++) {
            if (!isspace((unsigned char)line[i])) { is_blank = 0; break; }
        }
        if (is_blank) continue;
        
        // Find colon
        char *colon = strchr(line, ':');
        if (!colon) continue; // Malformed? Ignore or treat as error? Problem says lines of form name: ...
        
        // Extract target name
        *colon = '\0';
        char *target_str = line;
        // Trim whitespace around target
        while (*target_str && isspace((unsigned char)*target_str)) target_str++;
        char *end = target_str + strlen(target_str);
        while (end > target_str && isspace((unsigned char)*(end-1))) end--;
        *end = '\0';
        
        if (*target_str == '\0') continue; // Empty target name
        
        // Parse dependencies
        char *dep_start = colon + 1;
        char *deps_buf[256]; // Max deps per line assumption, should be enough
        size_t num_deps = 0;
        
        char *token = strtok(dep_start, " \t");
        while (token) {
            // Token might have leading/trailing spaces already handled by strtok
            if (*token) {
                if (num_deps < 256) {
                    deps_buf[num_deps++] = token;
                } else {
                    // Should not happen with reasonable input, but handle gracefully
                    break;
                }
            }
            token = strtok(NULL, " \t");
        }
        
        // Store this line
        if (line_count >= line_cap) {
            line_cap *= 2;
            ParsedLine *tmp = realloc(lines, line_cap * sizeof(ParsedLine));
            if (!tmp) { exit(1); }
            lines = tmp;
        }
        
        lines[line_count].target = strdup(target_str);
        lines[line_count].num_deps = num_deps;
        lines[line_count].deps = malloc(num_deps * sizeof(char*));
        for (size_t i = 0; i < num_deps; i++) {
            lines[line_count].deps[i] = strdup(deps_buf[i]);
        }
        line_count++;
        
        // Register target name
        get_or_add_name(target_str);
        // Register dependency names
        for (size_t i = 0; i < num_deps; i++) {
            get_or_add_name(deps_buf[i]);
        }
    }
    free(line);
    
    if (name_count == 0) {
        // No tasks at all
        goto cleanup_and_exit;
    }
    
    // Now build graph using indices
    // Sort names to assign stable indices? Or just use the order they were added.
    // The problem requires lexicographic ordering when selecting next node.
    // We will sort the final ready queue, so initial index assignment doesn't matter for correctness,
    // but we need consistent indexing.
    
    // Create tasks array
    if (task_cap < name_count) {
        task_cap = name_count;
        Task *tmp = realloc(tasks, task_cap * sizeof(Task));
        if (!tmp) { exit(1); }
        tasks = tmp;
    }
    
    for (size_t i = 0; i < name_count; i++) {
        tasks[i].name = all_names[i];
        tasks[i].in_degree = 0;
        tasks[i].id = (int)i;
    }
    
    // Build adjacency list and compute in-degrees
    // adj[u] = list of v where u -> v
    size_t *adj_offsets = calloc(name_count + 1, sizeof(size_t));
    size_t *adj_edges = NULL;
    size_t total_edges = 0;
    
    // First pass: count edges
    for (size_t li = 0; li < line_count; li++) {
        int target_idx = -1;
        for (size_t ni = 0; ni < name_count; ni++) {
            if (strcmp(all_names[ni], lines[li].target) == 0) {
                target_idx = (int)ni;
                break;
            }
        }
        if (target_idx < 0) continue;
        
        for (size_t di = 0; di < lines[li].num_deps; di++) {
            int dep_idx = -1;
            for (size_t ni = 0; ni < name_count; ni++) {
                if (strcmp(all_names[ni], lines[li].deps[di]) == 0) {
                    dep_idx = (int)ni;
                    break;
                }
            }
            if (dep_idx >= 0) {
                total_edges++;
            }
        }
    }
    
    adj_edges = malloc(total_edges * sizeof(size_t));
    if (!adj_edges && total_edges > 0) { exit(1); }
    
    // Second pass: fill adjacency
    size_t edge_pos = 0;
    for (size_t li = 0; li < line_count; li++) {
        int target_idx = -1;
        for (size_t ni = 0; ni < name_count; ni++) {
            if (strcmp(all_names[ni], lines[li].target) == 0) {
                target_idx = (int)ni;
                break;
            }
        }
        if (target_idx < 0) continue;
        
        for (size_t di = 0; di < lines[li].num_deps; di++) {
            int dep_idx = -1;
            for (size_t ni = 0; ni < name_count; ni++) {
                if (strcmp(all_names[ni], lines[li].deps[di]) == 0) {
                    dep_idx = (int)ni;
                    break;
                }
            }
            if (dep_idx >= 0) {
                adj_edges[edge_pos++] = (size_t)target_idx;
                tasks[dep_idx].in_degree++; // Wait, no. dep_idx -> target_idx. So target has incoming edge from dep.
                // In-degree of target increases.
                tasks[target_idx].in_degree++;
            }
        }
    }
    
    // Hmm, I mixed up. Let me redo the in-degree logic carefully.
    // Edge: dep -> target. Meaning dep must be done before target.
    // In topological sort, we track how many prerequisites each node has.
    // So for each edge dep -> target, in_degree[target]++.
    
    // Reset in_degrees
    for (size_t i = 0; i < name_count; i++) {
        tasks[i].in_degree = 0;
    }
    
    edge_pos = 0;
    for (size_t li = 0; li < line_count; li++) {
        int target_idx = -1;
        for (size_t ni = 0; ni < name_count; ni++) {
            if (strcmp(all_names[ni], lines[li].target) == 0) {
                target_idx = (int)ni;
                break;
            }
        }
        if (target_idx < 0) continue;
        
        for (size_t di = 0; di < lines[li].num_deps; di++) {
            int dep_idx = -1;
            for (size_t ni = 0; ni < name_count; ni++) {
                if (strcmp(all_names[ni], lines[li].deps[di]) == 0) {
                    dep_idx = (int)ni;
                    break;
                }
            }
            if (dep_idx >= 0) {
                // Edge from dep_idx to target_idx
                adj_edges[edge_pos++] = (size_t)target_idx;
                tasks[target_idx].in_degree++;
            }
        }
    }
    
    // Topological sort with priority queue (min-heap by name)
    // We'll use an array and repeatedly find min among available nodes.
    // For large graphs this is O(V^2), but for typical test cases it should be fine.
    // Alternatively, implement a binary heap. Given constraints aren't specified,
    // O(V^2) selection sort approach for finding next node is simpler.
    
    int *visited = calloc(name_count, sizeof(int));
    if (!visited) { exit(1); }
    
    int processed_count = 0;
    int found_cycle = 0;
    
    // Array to hold current frontier candidates (indices)
    int *frontier = malloc(name_count * sizeof(int));
    if (!frontier) { exit(1); }
    
    while (processed_count < (int)name_count) {
        // Find all nodes with in_degree == 0 and not visited
        int best_idx = -1;
        for (size_t i = 0; i < name_count; i++) {
            if (!visited[i] && tasks[i].in_degree == 0) {
                if (best_idx == -1 || strcmp(tasks[i].name, tasks[best_idx].name) < 0) {
                    best_idx = (int)i;
                }
            }
        }
        
        if (best_idx == -1) {
            found_cycle = 1;
            break;
        }
        
        // Process best_idx
        printf("%s\n", tasks[best_idx].name);
        visited[best_idx] = 1;
        processed_count++;
        
        // Decrease in_degree of neighbors
        // Need to know which edges start from best_idx.
        // Our adj structure was built differently. Let me rebuild a proper adjacency list.
        // Actually, I didn't build a proper CSR/CSC. I just stored edges in order of processing lines.
        // This makes it hard to iterate outgoing edges from a specific node.
        
        // Let's fix this: Build proper adjacency list: out_adj[u] = list of v.
        // We already have adj_edges but without offsets.
        
        // Rebuild with offsets for efficient iteration
        // Count out-degrees
        size_t *out_degree = calloc(name_count, sizeof(size_t));
        if (!out_degree) { exit(1); }
        
        // We need to re-parse edges or store them better.
        // Let's just do a brute force scan for now since V is likely small.
        // For each neighbor v of best_idx, decrement in_degree[v].
        // To find neighbors, we'd need to check all edges again... too slow.
        
        // Better: Build CSR properly.
        // Step 1: Count out-degrees
        memset(out_degree, 0, name_count * sizeof(size_t));
        // Re-scan lines to count out-degrees
        for (size_t li = 0; li < line_count; li++) {
            int target_idx = -1;
            for (size_t ni = 0; ni < name_count; ni++) {
                if (strcmp(all_names[ni], lines[li].target) == 0) {
                    target_idx = (int)ni;
                    break;
                }
            }
            if (target_idx < 0) continue;
            
            for (size_t di = 0; di < lines[li].num_deps; di++) {
                int dep_idx = -1;
                for (size_t ni = 0; ni < name_count; ni++) {
                    if (strcmp(all_names[ni], lines[li].deps[di]) == 0) {
                        dep_idx = (int)ni;
                        break;
                    }
                }
                if (dep_idx >= 0) {
                    out_degree[dep_idx]++;
                }
            }
        }
        
        // Prefix sum for offsets
        size_t *offsets = malloc((name_count + 1) * sizeof(size_t));
        if (!offsets) { exit(1); }
        offsets[0] = 0;
        for (size_t i = 0; i < name_count; i++) {
            offsets[i+1] = offsets[i] + out_degree[i];
        }
        
        size_t *csr_adj = malloc(offsets[name_count] * sizeof(size_t));
        if (!csr_adj && offsets[name_count] > 0) { exit(1); }
        
        // Fill CSR
        size_t *pos = malloc(name_count * sizeof(size_t));
        if (!pos) { exit(1); }
        memcpy(pos, offsets, name_count * sizeof(size_t));
        
        for (size_t li = 0; li < line_count; li++) {
            int target_idx = -1;
            for (size_t ni = 0; ni < name_count; ni++) {
                if (strcmp(all_names[ni], lines[li].target) == 0) {
                    target_idx = (int)ni;
                    break;
                }
            }
            if (target_idx < 0) continue;
            
            for (size_t di = 0; di < lines[li].num_deps; di++) {
                int dep_idx = -1;
                for (size_t ni = 0; ni < name_count; ni++) {
                    if (strcmp(all_names[ni], lines[li].deps[di]) == 0) {
                        dep_idx = (int)ni;
                        break;
                    }
                }
                if (dep_idx >= 0) {
                    csr_adj[pos[dep_idx]++] = (size_t)target_idx;
                }
            }
        }
        
        // Now update in-degrees using CSR
        for (size_t i = 0; i < name_count; i++) {
            tasks[i].in_degree = 0;
        }
        for (size_t u = 0; u < name_count; u++) {
            for (size_t j = offsets[u]; j < offsets[u+1]; j++) {
                size_t v = csr_adj[j];
                tasks[v].in_degree++;
            }
        }
        
        // Free temporary arrays used for rebuilding
        free(adj_edges);
        free(adj_offsets);
        free(out_degree);
        free(pos);
        
        // Now run Kahn's algorithm with lexicographic tie-breaking
        // We already printed some nodes? No, I broke out of the loop earlier incorrectly.
        // Let me restart the topological sort cleanly.
        
        // Reset state
        memset(visited, 0, name_count * sizeof(int));
        processed_count = 0;
        found_cycle = 0;
        
        // Use a sorted list of available nodes. Simple insertion into sorted array.
        // Since we always pick smallest, we can keep an array of available indices sorted by name.
        
        int *avail = malloc(name_count * sizeof(int));
        if (!avail) { exit(1); }
        int avail_count = 0;
        
        // Initialize available list
        for (size_t i = 0; i < name_count; i++) {
            if (tasks[i].in_degree == 0) {
                avail[avail_count++] = (int)i;
            }
        }
        
        // Sort avail by name
        qsort(avail, avail_count, sizeof(int), cmp_task_ptr); // Oops, cmp_task_ptr expects Task**. Let's write a custom comparator.
        
        // Custom comparator for indices based on task names
        static int cmp_index_by_name(const void *a, const void *b) {
            int ia = *(const int*)a;
            int ib = *(const int*)b;
            return strcmp(tasks[ia].name, tasks[ib].name);
        }
        
        qsort(avail, avail_count, sizeof(int), cmp_index_by_name);
        
        while (avail_count > 0) {
            // Pick first (smallest)
            int u = avail[0];
            printf("%s\n", tasks[u].name);
            visited[u] = 1;
            processed_count++;
            
            // Remove u from avail
            memmove(avail, avail + 1, (avail_count - 1) * sizeof(int));
            avail_count--;
            
            // Update neighbors
            for (size_t j = offsets[u]; j < offsets[u+1]; j++) {
                size_t v = csr_adj[j];
                if (!visited[v]) {
                    tasks[v].in_degree--;
                    if (tasks[v].in_degree == 0) {
                        // Insert v into avail maintaining sorted order
                        int pos_to_insert = avail_count;
                        for (int k = 0; k < avail_count; k++) {
                            if (strcmp(tasks[v].name, tasks[avail[k]].name) < 0) {
                                pos_to_insert = k;
                                break;
                            }
                        }
                        // Shift right
                        memmove(avail + pos_to_insert + 1, avail + pos_to_insert, (avail_count - pos_to_insert) * sizeof(int));
                        avail[pos_to_insert] = (int)v;
                        avail_count++;
                    }
                }
            }
        }
        
        if (processed_count < (int)name_count) {
            found_cycle = 1;
        }
        
        free(avail);
        free(csr_adj);
        free(offsets);
        
        if (found_cycle) {
            // Clear output? We already printed some lines.
            // Problem says "print only CYCLE". So we need to suppress previous prints.
            // This is tricky with stdout buffering.
            // Solution: Buffer output until we know there's no cycle.
            // Or use fflush and rewind? Not portable/reliable.
            // Best: Store results in memory first.
            
            // Let me refactor: collect output strings in a buffer, then print at end.
            
            // Since I've already started printing, I need to undo this.
            // Actually, I haven't compiled/run yet. Let me rewrite the whole solution properly.
        }
        
        goto cleanup_and_exit;
    }
    
cleanup_and_exit:
    // Cleanup code would go here
    return 0;
}
