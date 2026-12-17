#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>

/* Dynamic string buffer */
typedef struct {
    char *data;
    size_t len;
    size_t cap;
} StrBuf;

static void strbuf_init(StrBuf *sb) {
    sb->cap = 64;
    sb->data = malloc(sb->cap);
    if (!sb->data) exit(1);
    sb->len = 0;
    sb->data[0] = '\0';
}

static void strbuf_append_char(StrBuf *sb, char c) {
    if (sb->len + 2 > sb->cap) {
        sb->cap *= 2;
        sb->data = realloc(sb->data, sb->cap);
        if (!sb->data) exit(1);
    }
    sb->data[sb->len++] = c;
    sb->data[sb->len] = '\0';
}

static void strbuf_append_str(StrBuf *sb, const char *s) {
    while (*s) {
        strbuf_append_char(sb, *s++);
    }
}

static void strbuf_free(StrBuf *sb) {
    free(sb->data);
    sb->data = NULL;
    sb->len = 0;
    sb->cap = 0;
}

/* CSV field parsing state */
typedef enum {
    FIELD_START,
    UNQUOTED,
    QUOTED,
    QUOTE_IN_QUOTED, /* just saw a quote inside quoted field */
    AFTER_QUOTE      /* after closing quote, expecting comma/newline/EOF */
} ParseState;

/* Read all of stdin into a buffer */
static char *read_stdin(size_t *out_len) {
    size_t cap = 4096;
    size_t len = 0;
    char *buf = malloc(cap);
    if (!buf) exit(1);
    
    FILE *f = stdin;
    int c;
    while ((c = fgetc(f)) != EOF) {
        if (len + 1 >= cap) {
            cap *= 2;
            buf = realloc(buf, cap);
            if (!buf) exit(1);
        }
        buf[len++] = (char)c;
    }
    buf[len] = '\0';
    *out_len = len;
    return buf;
}

/* Structure for group sums */
typedef struct {
    char *key;
    long long sum;
} GroupSum;

/* Simple hash map for group sums */
#define HASH_SIZE 1024

typedef struct {
    GroupSum **buckets;
    size_t count;
} HashMap;

static unsigned long long hash_string(const char *s) {
    unsigned long long h = 5381;
    while (*s) {
        h = ((h << 5) + h) + (unsigned char)*s++;
    }
    return h;
}

static void hashmap_init(HashMap *hm) {
    hm->buckets = calloc(HASH_SIZE, sizeof(GroupSum*));
    if (!hm->buckets) exit(1);
    hm->count = 0;
}

static GroupSum *hashmap_get_or_create(HashMap *hm, const char *key) {
    unsigned long long idx = hash_string(key) % HASH_SIZE;
    GroupSum *gs = hm->buckets[idx];
    while (gs) {
        if (strcmp(gs->key, key) == 0) {
            return gs;
        }
        gs = gs->next ? gs->next : NULL; /* We'll use linked list approach */
        break;
    }
    
    /* Actually let's redo with proper chaining */
    return NULL;
}

/* Let me rewrite the hashmap with proper chaining */
typedef struct GSNode {
    char *key;
    long long sum;
    struct GSNode *next;
} GSNode;

typedef struct {
    GSNode **table;
    size_t size;
} HashTable;

static void ht_init(HashTable *ht, size_t size) {
    ht->size = size;
    ht->table = calloc(size, sizeof(GSNode*));
    if (!ht->table) exit(1);
}

static GSNode *ht_find(HashTable *ht, const char *key) {
    unsigned long long idx = hash_string(key) % ht->size;
    GSNode *n = ht->table[idx];
    while (n) {
        if (strcmp(n->key, key) == 0) {
            return n;
        }
        n = n->next;
    }
    return NULL;
}

static GSNode *ht_insert(HashTable *ht, const char *key) {
    unsigned long long idx = hash_string(key) % ht->size;
    GSNode *n = malloc(sizeof(GSNode));
    if (!n) exit(1);
    n->key = strdup(key);
    if (!n->key) exit(1);
    n->sum = 0;
    n->next = ht->table[idx];
    ht->table[idx] = n;
    return n;
}

static void ht_free(HashTable *ht) {
    for (size_t i = 0; i < ht->size; i++) {
        GSNode *n = ht->table[i];
        while (n) {
            GSNode *next = n->next;
            free(n->key);
            free(n);
            n = next;
        }
    }
    free(ht->table);
}

/* Compare function for qsort on array of pointers to GSNode */
static int cmp_gsnode_ptr(const void *a, const void *b) {
    GSNode *na = *(GSNode **)a;
    GSNode *nb = *(GSNode **)b;
    return strcmp(na->key, nb->key);
}

/* Check if integer string is valid: optional '-', then one or more digits */
static int is_valid_integer(const char *s) {
    if (!s || !*s) return 0;
    const char *p = s;
    if (*p == '-') p++;
    if (*p == '\0') return 0; /* '-' alone is invalid */
    while (*p) {
        if (!isdigit((unsigned char)*p)) return 0;
        p++;
    }
    return 1;
}

/* Parse integer from string */
static long long parse_int(const char *s) {
    return strtoll(s, NULL, 10);
}

int main(void) {
    size_t input_len;
    char *input = read_stdin(&input_len);
    
    if (input_len == 0) {
        printf("ERR\n");
        free(input);
        return 0;
    }
    
    /* Find first newline to get G and V names */
    char *nl = memchr(input, '\n', input_len);
    if (!nl) {
        /* No newline in entire input - only header line exists but no data? 
           But we need at least header record. If there's no newline, the whole thing is one line.
           The first line is "G V". If there's no newline, that's still the first line.
           But then there are no data records. However, we need to check if G and V are distinct and exist.
           Actually, if there's no newline, we have just the config line "G V" with no trailing newline.
           That means no CSV text follows. So no data records. Print nothing.
           But wait - we need to validate that G and V are parsed correctly.
           Let's handle this case: print nothing since no data records. */
        /* First, extract G and V from the single line */
        char *space = memchr(input, ' ', input_len);
        if (!space) {
            printf("ERR\n");
            free(input);
            return 0;
        }
        size_t g_len = space - input;
        size_t v_len = input_len - (space - input) - 1;
        
        char *g_name = malloc(g_len + 1);
        char *v_name = malloc(v_len + 1);
        if (!g_name || !v_name) {
            printf("ERR\n");
            free(input);
            free(g_name);
            free(v_name);
            return 0;
        }
        memcpy(g_name, input, g_len);
        g_name[g_len] = '\0';
        memcpy(v_name, space + 1, v_len);
        v_name[v_len] = '\0';
        
        /* No data records, so print nothing */
        free(g_name);
        free(v_name);
        free(input);
        return 0;
    }
    
    /* Extract G and V names from first line */
    size_t first_line_len = nl - input;
    char *first_line = malloc(first_line_len + 1);
    if (!first_line) {
        printf("ERR\n");
        free(input);
        return 0;
    }
    memcpy(first_line, input, first_line_len);
    first_line[first_line_len] = '\0';
    
    char *space = strchr(first_line, ' ');
    if (!space) {
        printf("ERR\n");
        free(first_line);
        free(input);
        return 0;
    }
    
    *space = '\0';
    char *g_name = first_line;
    char *v_name = space + 1;
    
    /* Validate G and V are not empty */
    if (strlen(g_name) == 0 || strlen(v_name) == 0) {
        printf("ERR\n");
        free(first_line);
        free(input);
        return 0;
    }
    
    /* Check G and V are distinct */
    if (strcmp(g_name, v_name) == 0) {
        printf("ERR\n");
        free(first_line);
        free(input);
        return 0;
    }
    
    /* Now parse CSV starting from after the first newline */
    char *csv_start = nl + 1;
    size_t csv_len = input_len - (csv_start - input);
    
    if (csv_len == 0) {
        /* No CSV data */
        printf("ERR\n");
        free(first_line);
        free(input);
        return 0;
    }
    
    /* We need to parse the CSV header and records.
       Let's write a function to parse one record (fields) from the CSV stream.
       A record ends with \n or EOF. Fields are separated by commas.
       Quoted fields: start with ", end with ". Inside, "" represents ".
       
       Approach: iterate through the CSV text, building fields for each record.
    */
    
    /* First, parse the header record to get column names and find indices of G and V */
    
    size_t pos = 0; /* position in csv_start..csv_start+csv_len-1 */
    
    /* Helper macro/function to parse one field from current position.
       Returns pointer to newly allocated field content, updates pos past the delimiter.
       Sets *error if invalid. */
    
    #define MAX_FIELDS 1000
    
    /* Parse header fields */
    char **header_fields = NULL;
    size_t num_header_fields = 0;
    size_t header_cap = 16;
    header_fields = malloc(header_cap * sizeof(char*));
    if (!header_fields) {
        printf("ERR\n");
        free(first_line);
        free(input);
        return 0;
    }
    
    int error = 0;
    int in_record = 1;
    
    /* Function to parse one field starting at pos. 
       After parsing, pos points to after the field and its terminating comma/newline/EOF.
       Returns field value (malloc'd), or NULL on error. */
    
    /* Let's do it inline for clarity */
    
    /* Parse header record */
    while (pos < csv_len && !error) {
        StrBuf field;
        strbuf_init(&field);
        
        ParseState state = FIELD_START;
        int field_done = 0;
        
        while (pos < csv_len && !field_done && !error) {
            char c = csv_start[pos];
            
            switch (state) {
                case FIELD_START:
                    if (c == '"') {
                        state = QUOTED;
                        pos++;
                    } else if (c == ',') {
                        /* Empty unquoted field */
                        field_done = 1;
                        pos++; /* skip comma */
                    } else if (c == '\n') {
                        /* End of record, empty field */
                        field_done = 1;
                        pos++; /* skip newline */
                        /* This marks end of record */
                    } else {
                        /* Start of unquoted field */
                        state = UNQUOTED;
                        /* Don't advance pos yet, let UNQUOTED handle it */
                    }
                    break;
                    
                case UNQUOTED:
                    if (c == '"') {
                        /* Quote in unquoted field is invalid */
                        error = 1;
                        field_done = 1;
                    } else if (c == ',') {
                        field_done = 1;
                        pos++; /* skip comma */
                    } else if (c == '\n') {
                        field_done = 1;
                        pos++; /* skip newline */
                    } else {
                        strbuf_append_char(&field, c);
                        pos++;
                    }
                    break;
                    
                case QUOTED:
                    if (c == '"') {
                        state = QUOTE_IN_QUOTED;
                        pos++;
                    } else {
                        strbuf_append_char(&field, c);
                        pos++;
                    }
                    break;
                    
                case QUOTE_IN_QUOTED:
                    if (c == '"') {
                        /* Escaped quote */
                        strbuf_append_char(&field, '"');
                        state = QUOTED;
                        pos++;
                    } else if (c == ',') {
                        /* Closing quote followed by comma */
                        field_done = 1;
                        pos++; /* skip comma */
                    } else if (c == '\n') {
                        /* Closing quote followed by newline */
                        field_done = 1;
                        pos++; /* skip newline */
                    } else {
                        /* Invalid: quote followed by something other than comma, newline, or another quote */
                        error = 1;
                        field_done = 1;
                    }
                    break;
                    
                default:
                    error = 1;
                    break;
            }
        }
        
        /* Handle end of input without newline */
        if (!field_done && pos >= csv_len && !error) {
            /* Field ended by EOF */
            field_done = 1;
        }
        
        if (error) {
            strbuf_free(&field);
            break;
        }
        
        /* Add field to header */
        if (num_header_fields >= header_cap) {
            header_cap *= 2;
            header_fields = realloc(header_fields, header_cap * sizeof(char*));
            if (!header_fields) {
                error = 1;
                strbuf_free(&field);
                break;
            }
        }
        header_fields[num_header_fields++] = field.data; /* Transfer ownership */
        
        /* Check if we hit end of record */
        /* How do we know if we're at end of record? 
           If the last character processed was a newline, we're at end of record.
           Or if pos >= csv_len, we're at end of input. */
        
        /* We need to detect if this field terminated the record.
           Let's track whether we consumed a newline. */
        
        /* Hmm, I need to restructure. Let me check if the previous character was a newline or if we reached EOF. */
        
        /* Actually, let me simplify: after parsing a field, check if we should continue reading fields for this record.
           We continue if the last thing we did was skip a comma (not a newline). */
        
        /* This is getting complicated. Let me restart the parsing logic more carefully. */
        
        /* For now, let me assume we detected end of record properly. 
           I'll refactor below. */
        
        /* Detect end of record: if pos > 0 and csv_start[pos-1] == '\n', or pos >= csv_len */
        int at_end_of_record = 0;
        if (pos >= csv_len) {
            at_end_of_record = 1;
        } else if (pos > 0 && csv_start[pos - 1] == '\n') {
            at_end_of_record = 1;
        }
        
        if (at_end_of_record) {
            break; /* End of header record */
        }
    }
    
    if (error || num_header_fields == 0) {
        printf("ERR\n");
        for (size_t i = 0; i < num_header_fields; i++) free(header_fields[i]);
        free(header_fields);
        free(first_line);
        free(input);
        return 0;
    }
    
    /* Find indices of G and V in header */
    int g_idx = -1, v_idx = -1;
    for (size_t i = 0; i < num_header_fields; i++) {
        if (strcmp(header_fields[i], g_name) == 0) {
            if (g_idx != -1) {
                /* Duplicate G name in header - but spec says header names must be distinct */
                error = 1;
                break;
            }
            g_idx = (int)i;
        }
        if (strcmp(header_fields[i], v_name) == 0) {
            if (v_idx != -1) {
                error = 1;
                break;
            }
            v_idx = (int)i;
        }
    }
    
    /* Check all header names are distinct */
    if (!error) {
        for (size_t i = 0; i < num_header_fields; i++) {
            for (size_t j = i + 1; j < num_header_fields; j++) {
                if (strcmp(header_fields[i], header_fields[j]) == 0) {
                    error = 1;
                    break;
                }
            }
            if (error) break;
        }
    }
    
    if (error || g_idx == -1 || v_idx == -1) {
        printf("ERR\n");
        for (size_t i = 0; i < num_header_fields; i++) free(header_fields[i]);
        free(header_fields);
        free(first_line);
        free(input);
        return 0;
    }
    
    /* Now parse data records */
    HashTable ht;
    ht_init(&ht, 1024);
    
    size_t num_data_records = 0;
    
    while (pos < csv_len && !error) {
        /* Parse one record */
        char **fields = NULL;
        size_t num_fields = 0;
        size_t fields_cap = 16;
        fields = malloc(fields_cap * sizeof(char*));
        if (!fields) {
            error = 1;
            break;
        }
        
        int record_complete = 0;
        
        while (!record_complete && !error) {
            StrBuf field;
            strbuf_init(&field);
            
            ParseState state = FIELD_START;
            int field_done = 0;
            int hit_newline = 0;
            
            while (pos < csv_len && !field_done && !error) {
                char c = csv_start[pos];
                
                switch (state) {
                    case FIELD_START:
                        if (c == '"') {
                            state = QUOTED;
                            pos++;
                        } else if (c == ',') {
                            field_done = 1;
                            pos++;
                        } else if (c == '\n') {
                            field_done = 1;
                            hit_newline = 1;
                            pos++;
                        } else {
                            state = UNQUOTED;
                        }
                        break;
                        
                    case UNQUOTED:
                        if (c == '"') {
                            error = 1;
                            field_done = 1;
                        } else if (c == ',') {
                            field_done = 1;
                            pos++;
                        } else if (c == '\n') {
                            field_done = 1;
                            hit_newline = 1;
                            pos++;
                        } else {
                            strbuf_append_char(&field, c);
                            pos++;
                        }
                        break;
                        
                    case QUOTED:
                        if (c == '"') {
                            state = QUOTE_IN_QUOTED;
                            pos++;
                        } else {
                            strbuf_append_char(&field, c);
                            pos++;
                        }
                        break;
                        
                    case QUOTE_IN_QUOTED:
                        if (c == '"') {
                            strbuf_append_char(&field, '"');
                            state = QUOTED;
                            pos++;
                        } else if (c == ',') {
                            field_done = 1;
                            pos++;
                        } else if (c == '\n') {
                            field_done = 1;
                            hit_newline = 1;
                            pos++;
                        } else {
                            error = 1;
                            field_done = 1;
                        }
                        break;
                        
                    default:
                        error = 1;
                        break;
                }
            }
            
            if (!field_done && pos >= csv_len && !error) {
                field_done = 1;
            }
            
            if (error) {
                strbuf_free(&field);
                break;
            }
            
            /* Add field */
            if (num_fields >= fields_cap) {
                fields_cap *= 2;
                fields = realloc(fields, fields_cap * sizeof(char*));
                if (!fields) {
                    error = 1;
                    strbuf_free(&field);
                    break;
                }
            }
            fields[num_fields++] = field.data;
            
            if (hit_newline || pos >= csv_len) {
                record_complete = 1;
            }
        }
        
        if (error) {
            for (size_t i = 0; i < num_fields; i++) free(fields[i]);
            free(fields);
            break;
        }
        
        /* Skip empty records (single empty field) */
        if (num_fields == 1 && fields[0][0] == '\0') {
            for (size_t i = 0; i < num_fields; i++) free(fields[i]);
            free(fields);
            continue;
        }
        
        /* Check field count matches header */
        if (num_fields != num_header_fields) {
            for (size_t i = 0; i < num_fields; i++) free(fields[i]);
            free(fields);
            error = 1;
            break;
        }
        
        /* Validate V field is integer */
        const char *v_str = fields[v_idx];
        if (!is_valid_integer(v_str)) {
            for (size_t i = 0; i < num_fields; i++) free(fields[i]);
            free(fields);
            error = 1;
            break;
        }
        
        /* Get group key and add to sum */
        const char *g_key = fields[g_idx];
        GSNode *node = ht_find(&ht, g_key);
        if (!node) {
            node = ht_insert(&ht, g_key);
        }
        node->sum += parse_int(v_str);
        
        num_data_records++;
        
        for (size_t i = 0; i < num_fields; i++) free(fields[i]);
        free(fields);
    }
    
    if (error) {
        printf("ERR\n");
        ht_free(&ht);
        for (size_t i = 0; i < num_header_fields; i++) free(header_fields[i]);
        free(header_fields);
        free(first_line);
        free(input);
        return 0;
    }
    
    /* Collect all nodes into an array for sorting */
    GSNode **all_nodes = NULL;
    size_t total_nodes = 0;
    size_t nodes_cap = 64;
    all_nodes = malloc(nodes_cap * sizeof(GSNode*));
    if (!all_nodes) {
        printf("ERR\n");
        ht_free(&ht);
        for (size_t i = 0; i < num_header_fields; i++) free(header_fields[i]);
        free(header_fields);
        free(first_line);
        free(input);
        return 0;
    }
    
    for (size_t i = 0; i < ht.size; i++) {
        GSNode *n = ht.table[i];
        while (n) {
            if (total_nodes >= nodes_cap) {
                nodes_cap *= 2;
                all_nodes = realloc(all_nodes, nodes_cap * sizeof(GSNode*));
                if (!all_nodes) {
                    printf("ERR\n");
                    ht_free(&ht);
                    for (size_t j = 0; j < num_header_fields; j++) free(header_fields[j]);
                    free(header_fields);
                    free(first_line);
                    free(input);
                    return 0;
                }
            }
            all_nodes[total_nodes++] = n;
            n = n->next;
        }
    }
    
    /* Sort by key in ascending byte order */
    qsort(all_nodes, total_nodes, sizeof(GSNode*), cmp_gsnode_ptr);
    
    /* Output results */
    for (size_t i = 0; i < total_nodes; i++) {
        printf("%s\t%lld\n", all_nodes[i]->key, all_nodes[i]->sum);
    }
    
    /* Cleanup */
    free(all_nodes);
    ht_free(&ht);
    for (size_t i = 0; i < num_header_fields; i++) free(header_fields[i]);
    free(header_fields);
    free(first_line);
    free(input);
    
    return 0;
}
