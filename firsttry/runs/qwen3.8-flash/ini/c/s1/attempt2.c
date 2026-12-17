#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>
#include <stdbool.h>

/* Trim leading and trailing whitespace (spaces and tabs) from a string in-place. Returns pointer to trimmed start. */
static char *trim(char *s) {
    while (*s == ' ' || *s == '\t') s++;
    if (*s == '\0') return s;
    char *end = s + strlen(s) - 1;
    while (end > s && (*end == ' ' || *end == '\t')) end--;
    *(end + 1) = '\0';
    return s;
}

/* Check if name is valid: one or more chars from A-Z, a-z, 0-9, _, ., - */
static bool is_valid_name(const char *name) {
    if (!name || *name == '\0') return false;
    for (const char *p = name; *p; p++) {
        char c = *p;
        if (!((c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z') || (c >= '0' && c <= '9') || c == '_' || c == '.' || c == '-')) {
            return false;
        }
    }
    return true;
}

/* Simple dynamic array for entries within a section */
typedef struct {
    char *key;
    char *value;
} Entry;

typedef struct {
    Entry *entries;
    size_t count;
    size_t capacity;
} Section;

/* Global storage for sections */
typedef struct {
    char *name;
    Section sec;
} SectionNode;

static SectionNode *sections = NULL;
static size_t num_sections = 0;
static size_t cap_sections = 0;

static void ensure_section_capacity(size_t needed) {
    if (needed > cap_sections) {
        size_t newcap = cap_sections ? cap_sections * 2 : 8;
        while (newcap < needed) newcap *= 2;
        sections = realloc(sections, newcap * sizeof(SectionNode));
        cap_sections = newcap;
    }
}

static Section *find_or_create_section(const char *name) {
    for (size_t i = 0; i < num_sections; i++) {
        if (strcmp(sections[i].name, name) == 0) {
            return &sections[i].sec;
        }
    }
    /* Create new section */
    ensure_section_capacity(num_sections + 1);
    sections[num_sections].name = strdup(name);
    sections[num_sections].sec.entries = NULL;
    sections[num_sections].sec.count = 0;
    sections[num_sections].sec.capacity = 0;
    num_sections++;
    return &sections[num_sections - 1].sec;
}

static Section *find_section(const char *name) {
    for (size_t i = 0; i < num_sections; i++) {
        if (strcmp(sections[i].name, name) == 0) {
            return &sections[i].sec;
        }
    }
    return NULL;
}

static void set_entry(Section *sec, const char *key, const char *value) {
    for (size_t i = 0; i < sec->count; i++) {
        if (strcmp(sec->entries[i].key, key) == 0) {
            free(sec->entries[i].value);
            sec->entries[i].value = strdup(value);
            return;
        }
    }
    /* Add new entry */
    if (sec->count >= sec->capacity) {
        size_t newcap = sec->capacity ? sec->capacity * 2 : 4;
        sec->entries = realloc(sec->entries, newcap * sizeof(Entry));
        sec->capacity = newcap;
    }
    sec->entries[sec->count].key = strdup(key);
    sec->entries[sec->count].value = strdup(value);
    sec->count++;
}

static char *get_entry(Section *sec, const char *key) {
    if (!sec) return NULL;
    for (size_t i = 0; i < sec->count; i++) {
        if (strcmp(sec->entries[i].key, key) == 0) {
            return sec->entries[i].value;
        }
    }
    return NULL;
}

/* Comparator for sorting keys by byte value */
static int cmp_entries(const void *a, const void *b) {
    const Entry *ea = (const Entry *)a;
    const Entry *eb = (const Entry *)b;
    return strcmp(ea->key, eb->key);
}

int main(void) {
    char line[65536];
    int lineno = 0;
    bool in_queries = false;
    char *current_section_name = NULL;
    
    /* We need to track if we have seen at least one section header before any entry.
       The spec says: "invalid ... or is an entry before any section header."
       So current_section_name being NULL implies no section has been defined yet. */

    while (fgets(line, sizeof(line), stdin)) {
        lineno++;
        
        /* Remove trailing newline/carriage return */
        size_t len = strlen(line);
        while (len > 0 && (line[len-1] == '\n' || line[len-1] == '\r')) {
            line[--len] = '\0';
        }

        if (!in_queries) {
            /* Work on a copy or modify in place? Modify in place is fine as long as we trim carefully. */
            char *trimmed = trim(line);
            
            /* Check for --- separator */
            if (strcmp(trimmed, "---") == 0) {
                in_queries = true;
                continue;
            }

            /* Empty or only whitespace */
            if (*trimmed == '\0') {
                continue;
            }

            /* Comment */
            if (*trimmed == ';' || *trimmed == '#') {
                continue;
            }

            /* Section header: must be [name] exactly after trimming */
            if (*trimmed == '[') {
                /* Find closing ] */
                char *close = strchr(trimmed, ']');
                if (!close) {
                    printf("ERR %d\n", lineno);
                    return 0;
                }
                
                /* Ensure nothing follows the ] except what was already trimmed away (whitespace).
                   Since we are working with `trimmed`, close points to ']'. 
                   If there are characters after ']' in `trimmed`, it's invalid format unless they are spaces/tabs which were removed by trim.
                   Wait, trim removes trailing whitespace. So if the line was "[db] extra", trimmed would be "[db] extra".
                   Then close finds first ]. After close, we have " extra". This is invalid because the trimmed line is not just "[name]".
                   So we check if close is the last character of trimmed. */
                   
                if (*(close + 1) != '\0') {
                    printf("ERR %d\n", lineno);
                    return 0;
                }

                /* Extract name between [ and ] */
                *close = '\0';
                char *sec_name = trimmed + 1;
                sec_name = trim(sec_name); /* Trim inside brackets */
                
                if (!is_valid_name(sec_name)) {
                    printf("ERR %d\n", lineno);
                    return 0;
                }
                
                /* Set current section context */
                /* We don't strictly need to store current_section_name globally if we look up/insert into sections immediately,
                   but we need to know WHICH section to insert into. */
                current_section_name = strdup(sec_name);
                continue;
            }

            /* Entry: must contain = */
            char *eq = strchr(trimmed, '=');
            if (eq) {
                if (current_section_name == NULL) {
                    printf("ERR %d\n", lineno);
                    return 0;
                }
                
                *eq = '\0';
                char *key = trim(trimmed);
                char *value = trim(eq + 1);
                
                if (!is_valid_name(key)) {
                    printf("ERR %d\n", lineno);
                    return 0;
                }
                
                Section *sec = find_or_create_section(current_section_name);
                set_entry(sec, key, value);
                continue;
            }

            /* If none of the above matched, it's invalid */
            printf("ERR %d\n", lineno);
            return 0;
        } else {
            /* Query mode */
            char *trimmed = trim(line);
            if (*trimmed == '\0') continue; /* Skip empty lines in queries */
            
            /* Parse query: GET <section> <key> or KEYS <section> */
            /* Tokens separated by single space, well-formed. */
            
            char cmd[256];
            char arg1[256];
            char arg2[256];
            
            /* sscanf stops at whitespace. */
            int n = sscanf(trimmed, "%255s %255s %255s", cmd, arg1, arg2);
            
            if (n < 2) {
                /* Malformed query? Spec says "always well-formed". But safe to ignore or error? 
                   Usually tests won't send malformed queries. Let's assume valid. */
                continue;
            }
            
            if (strcmp(cmd, "GET") == 0) {
                if (n < 3) {
                    /* Missing key argument? Well-formed guarantee suggests this won't happen. */
                    printf("MISSING\n");
                    continue;
                }
                Section *sec = find_section(arg1);
                char *val = get_entry(sec, arg2);
                if (val) {
                    printf("%s\n", val);
                } else {
                    printf("MISSING\n");
                }
            } else if (strcmp(cmd, "KEYS") == 0) {
                Section *sec = find_section(arg1);
                if (!sec) {
                    printf("MISSING\n");
                } else {
                    if (sec->count == 0) {
                        printf("(none)\n");
                    } else {
                        /* Sort keys. Note: qsort modifies the order in the array. 
                           Subsequent queries will see sorted order if they rely on index, 
                           but our lookup uses strcmp so it's fine. 
                           However, repeated KEYS queries will re-sort. That's acceptable. */
                        qsort(sec->entries, sec->count, sizeof(Entry), cmp_entries);
                        for (size_t i = 0; i < sec->count; i++) {
                            if (i > 0) printf(" ");
                            printf("%s", sec->entries[i].key);
                        }
                        printf("\n");
                    }
                }
            }
        }
    }

    return 0;
}
