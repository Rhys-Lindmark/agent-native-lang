#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>

typedef struct {
    char *name;
    int in_degree;
} Task;

// Global state for simplicity in this single-file program
static char **all_names = NULL;
static size_t name_count = 0;
static size_t name_cap = 0;

static int get_or_add_name(const char *s) {
    // Linear search (O(N^2) overall, acceptable for typical test sizes)
    for (size_t i = 0; i < name_count; i++) {
        if (strcmp(all_names[i], s) == 0) return (int)i;
    }
    // Add new name
    if (name_count >= name_cap) {
        size_t new_cap = name_cap ? name_cap * 2 : 128;
        char **tmp = realloc(all_names, new_cap * sizeof(char*));
        if (!tmp) { exit(1); }
        all_names = tmp;
        name_cap = new_cap;
    }
    all_names[name_count] = strdup(s);
    if (!all_names[name_count]) { exit(1); }
    return (int)(name_count++);
}

typedef struct {
    char *target;
    char **deps;
    size_t num_deps;
} ParsedLine;

static int cmp_task_ptr(const void *a, const void *b) {
    const Task **ta = (const Task **)a;
    const Task **tb = (const Task **)b;
    return strcmp((*ta)->name, (*tb)->name);
}

// Comparator for indices based on task names
static Task *g_tasks; // Pointer to global tasks array for comparator access
static int cmp_index_by_name(const void *a, const void *b) {
    int ia = *(const int*)a;
    int ib = *(const int*)b;
    return strcmp(g_tasks[ia].name, g_tasks[ib].name);
}

int main(void) {
    // Dynamic arrays for parsed lines
    size_t line_cap = 128;
    size_t line_count = 0;
    ParsedLine *lines = malloc(line_cap * sizeof(ParsedLine));
    if (!lines) return 0;

    // Initialize global name storage
    name_cap = 128;
    all_names = malloc(name_cap * sizeof(char*));
    if (!all_names) { free(lines); return 0; }
    name_count = 0;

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
        if (!colon) continue; // Ignore malformed lines
        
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
        char *deps_buf[256]; 
        size_t num_deps = 0;
        
        char *token = strtok(dep_start, " \t");
        while (token) {
            if (*token) {
                if (num_deps < 256) {
                    deps_buf[num_deps++] = token;
                } else {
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
        goto cleanup_and_exit;
    }
    
    // Create tasks array
    Task *tasks = calloc(name_count, sizeof(Task));
    if (!tasks) { exit(1); }
    g_tasks = tasks;
    
    for (size_t i = 0; i < name_count; i++) {
        tasks[i].name = all_names[i];
        tasks[i].in_degree = 0;
    }
    
    // Build CSR Adjacency List: out_adj[u] contains v such that u -> v (u is dep of v)
    // Step 1: Count out-degrees and total edges
    size_t *out_degree = calloc(name_count, sizeof(size_t));
    if (!out_degree) { exit(1); }
    
    size_t total_edges = 0;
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
                total_edges++;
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
    
    size_t *csr_adj = malloc(total_edges * sizeof(size_t));
    if (!csr_adj && total_edges > 0) { exit(1); }
    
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
    
    // Compute in-degrees
    for (size_t u = 0; u < name_count; u++) {
        for (size_t j = offsets[u]; j < offsets[u+1]; j++) {
            size_t v = csr_adj[j];
            tasks[v].in_degree++;
        }
    }
    
    // Topological Sort with Lexicographic Tie-Breaking
    // We buffer the output to handle cycles correctly (print CYCLE instead of partial output)
    char **output_buffer = malloc(name_count * sizeof(char*));
    if (!output_buffer) { exit(1); }
    int output_count = 0;
    
    int *visited = calloc(name_count, sizeof(int));
    if (!visited) { exit(1); }
    
    int processed_count = 0;
    int found_cycle = 0;
    
    // Available nodes list, kept sorted by name
    int *avail = malloc(name_count * sizeof(int));
    if (!avail) { exit(1); }
    int avail_count = 0;
    
    // Initialize available list
    for (size_t i = 0; i < name_count; i++) {
        if (tasks[i].in_degree == 0) {
            avail[avail_count++] = (int)i;
        }
    }
    
    // Sort initial available list
    qsort(avail, avail_count, sizeof(int), cmp_index_by_name);
    
    while (avail_count > 0) {
        // Pick first (smallest)
        int u = avail[0];
        
        // Buffer output
        output_buffer[output_count++] = tasks[u].name;
        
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
                    if (pos_to_insert < avail_count) {
                        memmove(avail + pos_to_insert + 1, avail + pos_to_insert, (avail_count - pos_to_insert) * sizeof(int));
                    }
                    avail[pos_to_insert] = (int)v;
                    avail_count++;
                }
            }
        }
    }
    
    if (processed_count < (int)name_count) {
        found_cycle = 1;
    }
    
    // Output results
    if (found_cycle) {
        printf("CYCLE\n");
    } else {
        for (int i = 0; i < output_count; i++) {
            printf("%s\n", output_buffer[i]);
        }
    }
    
    // Cleanup
    free(avail);
    free(visited);
    free(output_buffer);
    free(csr_adj);
    free(offsets);
    free(pos);
    free(out_degree);
    free(tasks);
    
    for (size_t i = 0; i < line_count; i++) {
        free(lines[i].target);
        for (size_t j = 0; j < lines[i].num_deps; j++) {
            free(lines[i].deps[j]);
        }
        free(lines[i].deps);
    }
    free(lines);
    
    for (size_t i = 0; i < name_count; i++) {
        free(all_names[i]);
    }
    free(all_names);

cleanup_and_exit:
    return 0;
}
