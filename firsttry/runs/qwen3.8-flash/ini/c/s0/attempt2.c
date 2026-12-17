#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>

/* Trim leading and trailing whitespace (spaces and tabs) */
static char *trim(char *s) {
    while (*s == ' ' || *s == '\t') s++;
    if (*s == '\0') return s;
    char *end = s + strlen(s) - 1;
    while (end > s && (*end == ' ' || *end == '\t')) end--;
    *(end + 1) = '\0';
    return s;
}

/* Check if a name consists only of valid characters: A-Z, a-z, 0-9, _, ., - */
static int is_valid_name(const char *name) {
    if (name == NULL || *name == '\0') return 0;
    for (const char *p = name; *p; p++) {
        unsigned char c = (unsigned char)*p;
        if (!(isalnum(c) || c == '_' || c == '.' || c == '-')) {
            return 0;
        }
    }
    return 1;
}

/* Structure to hold key-value pairs in a section */
typedef struct {
    char *key;
    char *value;
} Entry;

/* Structure to hold a section with its entries */
typedef struct {
    char *name;
    Entry *entries;
    size_t num_entries;
    size_t capacity_entries;
} Section;

/* Global storage for sections */
static Section *sections = NULL;
static size_t num_sections = 0;
static size_t capacity_sections = 0;

/* Find or create a section by name. Returns pointer to the section. */
static Section *find_or_create_section(const char *name) {
    /* Search existing sections */
    for (size_t i = 0; i < num_sections; i++) {
        if (strcmp(sections[i].name, name) == 0) {
            return &sections[i];
        }
    }
    /* Create new section */
    if (num_sections >= capacity_sections) {
        capacity_sections = capacity_sections ? capacity_sections * 2 : 8;
        sections = realloc(sections, capacity_sections * sizeof(Section));
        if (!sections) {
            fprintf(stderr, "Out of memory\n");
            exit(1);
        }
    }
    Section *sec = &sections[num_sections++];
    sec->name = strdup(name);
    if (!sec->name) {
        fprintf(stderr, "Out of memory\n");
        exit(1);
    }
    sec->entries = NULL;
    sec->num_entries = 0;
    sec->capacity_entries = 0;
    return sec;
}

/* Find an entry in a section by key. Returns index or -1. */
static int find_entry_in_section(Section *sec, const char *key) {
    for (size_t i = 0; i < sec->num_entries; i++) {
        if (strcmp(sec->entries[i].key, key) == 0) {
            return (int)i;
        }
    }
    return -1;
}

/* Set or replace a key-value pair in a section. */
static void set_entry(Section *sec, const char *key, const char *value) {
    int idx = find_entry_in_section(sec, key);
    if (idx >= 0) {
        free(sec->entries[idx].value);
        sec->entries[idx].value = strdup(value);
        if (!sec->entries[idx].value) {
            fprintf(stderr, "Out of memory\n");
            exit(1);
        }
    } else {
        if (sec->num_entries >= sec->capacity_entries) {
            sec->capacity_entries = sec->capacity_entries ? sec->capacity_entries * 2 : 4;
            sec->entries = realloc(sec->entries, sec->capacity_entries * sizeof(Entry));
            if (!sec->entries) {
                fprintf(stderr, "Out of memory\n");
                exit(1);
            }
        }
        sec->entries[sec->num_entries].key = strdup(key);
        sec->entries[sec->num_entries].value = strdup(value);
        if (!sec->entries[sec->num_entries].key || !sec->entries[sec->num_entries].value) {
            fprintf(stderr, "Out of memory\n");
            exit(1);
        }
        sec->num_entries++;
    }
}

/* Comparator for sorting keys by byte value */
static int compare_entries(const void *a, const void *b) {
    const Entry *ea = (const Entry *)a;
    const Entry *eb = (const Entry *)b;
    return strcmp(ea->key, eb->key);
}

int main(void) {
    char *line = NULL;
    size_t line_len = 0;
    ssize_t read_result;
    int line_number = 0;
    int error_line = 0;
    int config_done = 0;
    Section *current_sec = NULL;

    /* First pass: parse config lines until --- or EOF */
    while ((read_result = getline(&line, &line_len, stdin)) != -1) {
        line_number++;
        
        /* Remove trailing newline/carriage return if present */
        size_t len = strlen(line);
        while (len > 0 && (line[len-1] == '\n' || line[len-1] == '\r')) {
            line[--len] = '\0';
        }

        /* Check for --- delimiter */
        if (strcmp(line, "---") == 0) {
            config_done = 1;
            break;
        }

        /* If already past config section, this shouldn't happen in first pass logic 
           but we break on --- so we're fine. */

        /* Trim the line for analysis */
        char *trimmed_copy = strdup(line);
        if (!trimmed_copy) {
             fprintf(stderr, "Out of memory\n");
             exit(1);
        }
        char *trimmed = trim(trimmed_copy);

        /* Skip empty lines after trimming */
        if (*trimmed == '\0') {
            free(trimmed_copy);
            continue;
        }

        /* Check for comment */
        if (trimmed[0] == ';' || trimmed[0] == '#') {
            free(trimmed_copy);
            continue;
        }

        /* Check for section header */
        if (trimmed[0] == '[') {
            /* Must end with ] */
            size_t tlen = strlen(trimmed);
            if (tlen < 2 || trimmed[tlen-1] != ']') {
                free(trimmed_copy);
                error_line = line_number;
                break;
            }
            /* Extract name between [ and ] */
            /* We need to duplicate the substring because trimmed points into trimmed_copy which will be freed */
            char *name_part = strndup(trimmed + 1, tlen - 2);
            if (!name_part) {
                free(trimmed_copy);
                fprintf(stderr, "Out of memory\n");
                exit(1);
            }
            
            /* Trim the name part itself */
            char *name = trim(name_part);
            
            if (!is_valid_name(name)) {
                free(name_part);
                free(trimmed_copy);
                error_line = line_number;
                break;
            }
            
            current_sec = find_or_create_section(name);
            
            free(name_part);
            free(trimmed_copy);
            continue;
        }

        /* Check for entry: must contain = */
        char *eq_pos = strchr(trimmed, '=');
        if (eq_pos == NULL) {
            /* Not a comment, not empty, not section header, no '=' -> invalid */
            free(trimmed_copy);
            error_line = line_number;
            break;
        }

        /* Entry before any section header is invalid */
        if (current_sec == NULL) {
            free(trimmed_copy);
            error_line = line_number;
            break;
        }

        /* Parse key and value */
        /* Key is text before first '=', trimmed */
        /* Value is text after it, trimmed */
        
        /* Split string safely */
        *eq_pos = '\0';
        char *key_raw = trimmed;
        char *val_raw = eq_pos + 1;
        
        char *key = trim(strdup(key_raw));
        char *val = trim(strdup(val_raw));
        
        if (!key || !val) {
            free(key);
            free(val);
            free(trimmed_copy);
            fprintf(stderr, "Out of memory\n");
            exit(1);
        }

        if (!is_valid_name(key)) {
            free(key);
            free(val);
            free(trimmed_copy);
            error_line = line_number;
            break;
        }

        set_entry(current_sec, key, val);
        
        free(key);
        free(val);
        free(trimmed_copy);
    }

    /* Free line buffer */
    free(line);

    /* If there was an error during config parsing, print ERR and exit */
    if (error_line > 0) {
        printf("ERR %d\n", error_line);
        /* Cleanup global structures? Not strictly necessary for competitive programming/short-lived processes, 
           but good practice. However, since we return immediately, OS handles it. */
        return 0;
    }

    /* Now handle queries if any remain */
    /* Reset getline state? No, just continue reading from stdin where we left off.
       Note: If we broke due to ---, we haven't consumed more than ---.
       If we hit EOF without ---, then no queries.
    */
    
    /* Read query lines */
    while ((read_result = getline(&line, &line_len, stdin)) != -1) {
        /* Remove trailing newline/carriage return */
        size_t len = strlen(line);
        while (len > 0 && (line[len-1] == '\n' || line[len-1] == '\r')) {
            line[--len] = '\0';
        }

        /* Parse query: GET <section> <key> or KEYS <section> */
        /* Tokens are separated by single space, always well-formed */
        
        char *cmd = strtok(line, " ");
        if (!cmd) continue; /* Empty line? Problem says query lines are well-formed, but safe guard */
        
        if (strcmp(cmd, "GET") == 0) {
            char *sec_name = strtok(NULL, " ");
            char *key_name = strtok(NULL, " ");
            
            if (!sec_name || !key_name) {
                // Malformed query according to spec "always well-formed", but handle gracefully
                printf("MISSING\n");
                continue;
            }
            
            // Find section
            Section *found_sec = NULL;
            for (size_t i = 0; i < num_sections; i++) {
                if (strcmp(sections[i].name, sec_name) == 0) {
                    found_sec = &sections[i];
                    break;
                }
            }
            
            if (!found_sec) {
                printf("MISSING\n");
                continue;
            }
            
            // Find key
            int idx = find_entry_in_section(found_sec, key_name);
            if (idx == -1) {
                printf("MISSING\n");
            } else {
                printf("%s\n", found_sec->entries[idx].value);
            }
            
        } else if (strcmp(cmd, "KEYS") == 0) {
            char *sec_name = strtok(NULL, " ");
            
            if (!sec_name) {
                printf("MISSING\n");
                continue;
            }
            
            // Find section
            Section *found_sec = NULL;
            for (size_t i = 0; i < num_sections; i++) {
                if (strcmp(sections[i].name, sec_name) == 0) {
                    found_sec = &sections[i];
                    break;
                }
            }
            
            if (!found_sec) {
                printf("MISSING\n");
                continue;
            }
            
            if (found_sec->num_entries == 0) {
                printf("(none)\n");
            } else {
                // Sort keys
                qsort(found_sec->entries, found_sec->num_entries, sizeof(Entry), compare_entries);
                
                // Print keys
                for (size_t i = 0; i < found_sec->num_entries; i++) {
                    if (i > 0) printf(" ");
                    printf("%s", found_sec->entries[i].key);
                }
                printf("\n");
            }
        } else {
            // Unknown command? Spec says only GET and KEYS.
            // Do nothing or print error? Spec doesn't say. Assume valid input.
        }
    }
    
    free(line);
    return 0;
}
