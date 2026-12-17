#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>
#include <errno.h>

/* Dynamic string buffer */
typedef struct {
    char *data;
    size_t len;
    size_t cap;
} sbuf;

static void sbuf_init(sbuf *b) {
    b->cap = 64;
    b->len = 0;
    b->data = malloc(b->cap);
    if (!b->data) exit(1);
}

static void sbuf_free(sbuf *b) {
    free(b->data);
    b->data = NULL;
    b->len = b->cap = 0;
}

static void sbuf_clear(sbuf *b) {
    b->len = 0;
}

static void sbuf_push(sbuf *b, int c) {
    if (b->len + 1 > b->cap) {
        b->cap *= 2;
        b->data = realloc(b->data, b->cap);
        if (!b->data) exit(1);
    }
    b->data[b->len++] = (char)c;
}

/* CSV parser state */
typedef enum {
    STATE_START_FIELD,
    STATE_UNQUOTED,
    STATE_QUOTING,
    STATE_QUOTE_IN_QUOTED
} csv_state;

/* Group entry for storing sums */
typedef struct {
    char *key;
    long long sum;
} group_entry;

static int cmp_group(const void *a, const void *b) {
    const group_entry *ga = a;
    const group_entry *gb = b;
    return strcmp(ga->key, gb->key);
}

int main(void) {
    /* Read first line: G V names */
    char line[4096];
    if (!fgets(line, sizeof(line), stdin)) {
        printf("ERR\n");
        return 0;
    }
    /* Remove trailing newline */
    size_t llen = strlen(line);
    if (llen > 0 && line[llen-1] == '\n') line[--llen] = '\0';
    if (llen > 0 && line[llen-1] == '\r') line[--llen] = '\0';

    /* Parse two space-separated names */
    char *gname = strtok(line, " ");
    char *vname = gname ? strtok(NULL, " ") : NULL;
    if (!gname || !vname) {
        printf("ERR\n");
        return 0;
    }

    /* We need to parse CSV from the rest of stdin.
       We'll read character by character and build fields. */
    
    /* First record is header */
    /* We need to detect when we're done with header and start data records */
    
    /* Strategy: parse all records one at a time.
       For each record, collect fields into an array of strings.
       The first record is the header. Validate it.
       Subsequent records are data. Validate field count and integer value.
       Accumulate sums per group key.
    */
    
    /* Fields storage for current record */
    #define MAX_FIELDS 1000
    char *fields[MAX_FIELDS];
    int nfields = 0;
    
    /* Current field being built */
    sbuf cur_field;
    sbuf_init(&cur_field);
    
    csv_state state = STATE_START_FIELD;
    int in_record = 0; /* whether we've started reading characters for a record */
    int last_was_newline = 0;
    int eof_reached = 0;
    
    /* Header info */
    int header_parsed = 0;
    int gcol_idx = -1, vcol_idx = -1;
    int header_ncols = 0;
    
    /* Groups storage */
    group_entry *groups = NULL;
    int ngroups = 0;
    int groups_cap = 0;
    
    /* Helper to add/lookup group */
    int find_or_add_group(const char *key) {
        for (int i = 0; i < ngroups; i++) {
            if (strcmp(groups[i].key, key) == 0) return i;
        }
        if (ngroups >= groups_cap) {
            groups_cap = groups_cap ? groups_cap * 2 : 64;
            groups = realloc(groups, groups_cap * sizeof(group_entry));
            if (!groups) exit(1);
        }
        groups[ngroups].key = strdup(key);
        if (!groups[ngroups].key) exit(1);
        groups[ngroups].sum = 0;
        return ngroups++;
    }
    
    /* Helper to finalize a field */
    void finish_field(void) {
        if (nfields >= MAX_FIELDS) {
            /* Too many fields, error later during validation */
            sbuf_clear(&cur_field);
            state = STATE_START_FIELD;
            return;
        }
        /* Null-terminate the field content */
        sbuf_push(&cur_field, '\0');
        fields[nfields] = strdup(cur_field.data);
        if (!fields[nfields]) exit(1);
        nfields++;
        sbuf_clear(&cur_field);
        state = STATE_START_FIELD;
    }
    
    /* Process one complete record (fields collected). Returns 0 on success, -1 on error */
    int process_record(void) {
        if (!header_parsed) {
            /* This is the header record */
            header_parsed = 1;
            header_ncols = nfields;
            
            /* Check distinctness */
            for (int i = 0; i < nfields; i++) {
                for (int j = i+1; j < nfields; j++) {
                    if (strcmp(fields[i], fields[j]) == 0) {
                        return -1;
                    }
                }
            }
            
            /* Find gcol and vcol */
            for (int i = 0; i < nfields; i++) {
                if (strcmp(fields[i], gname) == 0) {
                    if (gcol_idx != -1) return -1; /* duplicate match? shouldn't happen due to distinct check but safe */
                    gcol_idx = i;
                }
                if (strcmp(fields[i], vname) == 0) {
                    if (vcol_idx != -1) return -1;
                    vcol_idx = i;
                }
            }
            if (gcol_idx == -1 || vcol_idx == -1) return -1;
            
            return 0;
        } else {
            /* Data record */
            if (nfields != header_ncols) return -1;
            
            /* Get group key */
            const char *gkey = fields[gcol_idx];
            
            /* Get value field and parse as integer */
            const char *vstr = fields[vcol_idx];
            
            /* Validate integer: optional '-', then digits */
            int idx = 0;
            if (vstr[idx] == '-') idx++;
            if (idx >= (int)strlen(vstr)) return -1; /* no digits after minus or empty */
            while (idx < (int)strlen(vstr)) {
                if (!isdigit((unsigned char)vstr[idx])) return -1;
                idx++;
            }
            
            /* Parse long long */
            errno = 0;
            char *endptr;
            long long val = strtoll(vstr, &endptr, 10);
            if (errno == ERANGE || endptr != vstr + strlen(vstr)) return -1;
            
            int gi = find_or_add_group(gkey);
            groups[gi].sum += val;
            
            return 0;
        }
    }
    
    /* Main parsing loop */
    int c;
    while ((c = fgetc(stdin)) != EOF) {
        switch (state) {
        case STATE_START_FIELD:
            if (c == '"') {
                state = STATE_QUOTING;
                /* Don't push anything yet; the quote is not part of the field */
            } else if (c == ',') {
                /* Empty unquoted field */
                finish_field();
            } else if (c == '\n') {
                /* End of record with possibly empty last field */
                finish_field();
                /* Now we have a complete record */
                if (nfields == 1 && strlen(fields[0]) == 0) {
                    /* Single empty field record: skip */
                    for (int i = 0; i < nfields; i++) free(fields[i]);
                    nfields = 0;
                    continue;
                }
                if (process_record() < 0) {
                    printf("ERR\n");
                    goto cleanup_exit;
                }
                for (int i = 0; i < nfields; i++) free(fields[i]);
                nfields = 0;
            } else {
                sbuf_push(&cur_field, c);
                state = STATE_UNQUOTED;
            }
            break;
            
        case STATE_UNQUOTED:
            if (c == ',') {
                finish_field();
            } else if (c == '\n') {
                finish_field();
                if (nfields == 1 && strlen(fields[0]) == 0) {
                    for (int i = 0; i < nfields; i++) free(fields[i]);
                    nfields = 0;
                    continue;
                }
                if (process_record() < 0) {
                    printf("ERR\n");
                    goto cleanup_exit;
                }
                for (int i = 0; i < nfields; i++) free(fields[i]);
                nfields = 0;
            } else if (c == '"') {
                /* Quote inside unquoted field is invalid */
                printf("ERR\n");
                goto cleanup_exit;
            } else {
                sbuf_push(&cur_field, c);
            }
            break;
            
        case STATE_QUOTING:
            if (c == '"') {
                state = STATE_QUOTE_IN_QUOTED;
            } else {
                sbuf_push(&cur_field, c);
            }
            break;
            
        case STATE_QUOTE_IN_QUOTED:
            if (c == '"') {
                /* "" -> literal " */
                sbuf_push(&cur_field, '"');
                state = STATE_QUOTING;
            } else if (c == ',') {
                /* Closing quote followed by comma: end of quoted field */
                finish_field();
            } else if (c == '\n') {
                /* Closing quote followed by newline: end of quoted field and record */
                finish_field();
                if (nfields == 1 && strlen(fields[0]) == 0) {
                    for (int i = 0; i < nfields; i++) free(fields[i]);
                    nfields = 0;
                    continue;
                }
                if (process_record() < 0) {
                    printf("ERR\n");
                    goto cleanup_exit;
                }
                for (int i = 0; i < nfields; i++) free(fields[i]);
                nfields = 0;
            } else {
                /* Quote followed by something else: invalid */
                printf("ERR\n");
                goto cleanup_exit;
            }
            break;
        }
    }
    
    /* Handle EOF: if we were in the middle of a record, finish it */
    if (state == STATE_QUOTING) {
        /* Unclosed quote */
        printf("ERR\n");
        goto cleanup_exit;
    }
    
    if (nfields > 0 || state == STATE_UNQUOTED || state == STATE_QUOTE_IN_QUOTED) {
        /* There's a pending field */
        if (state == STATE_UNQUOTED || state == STATE_QUOTE_IN_QUOTED) {
            finish_field();
        }
        /* If state was START_FIELD, there might be no pending field content, 
           but if we had pushed chars we'd be in UNQUOTED. 
           Actually if we're at EOF and state is START_FIELD with nfields==0, 
           that means empty input after last newline — nothing to do.
           But if we finished a field via finish_field above, nfields increased.
        */
        
        /* Check if this is a valid record ending */
        if (nfields > 0) {
            if (nfields == 1 && strlen(fields[0]) == 0) {
                /* Skip empty record */
            } else {
                if (process_record() < 0) {
                    printf("ERR\n");
                    goto cleanup_exit;
                }
            }
            for (int i = 0; i < nfields; i++) free(fields[i]);
            nfields = 0;
        }
    }
    
    /* Output results */
    if (ngroups > 0) {
        qsort(groups, ngroups, sizeof(group_entry), cmp_group);
        for (int i = 0; i < ngroups; i++) {
            printf("%s\t%lld\n", groups[i].key, groups[i].sum);
        }
    }
    
cleanup_exit:
    sbuf_free(&cur_field);
    for (int i = 0; i < nfields; i++) {
        if (fields[i]) free(fields[i]);
    }
    for (int i = 0; i < ngroups; i++) {
        free(groups[i].key);
    }
    free(groups);
    return 0;
}
