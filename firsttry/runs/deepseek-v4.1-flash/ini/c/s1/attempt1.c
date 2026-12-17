#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>

typedef struct {
    char *key;
    char *value;
    int used;
} Entry;

typedef struct {
    char *name;
    Entry *entries;
    int cap;
    int count;
} Section;

static Section *sections = NULL;
static int section_count = 0;
static int section_cap = 0;

static int valid_name(const char *s, size_t len) {
    if (len == 0) return 0;
    for (size_t i = 0; i < len; i++) {
        char c = s[i];
        if (!( (c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z') ||
               (c >= '0' && c <= '9') || c == '_' || c == '.' || c == '-' ))
            return 0;
    }
    return 1;
}

static int is_ws(char c) {
    return c == ' ' || c == '\t';
}

static void trim_range(const char *s, size_t *start, size_t *end) {
    size_t a = *start, b = *end;
    while (a < b && is_ws(s[a])) a++;
    while (b > a && is_ws(s[b-1])) b--;
    *start = a;
    *end = b;
}

static Section *find_section(const char *name, size_t len) {
    for (int i = 0; i < section_count; i++) {
        if (strlen(sections[i].name) == len && memcmp(sections[i].name, name, len) == 0)
            return &sections[i];
    }
    return NULL;
}

static Section *add_section(const char *name, size_t len) {
    if (section_count == section_cap) {
        section_cap = section_cap ? section_cap * 2 : 8;
        sections = realloc(sections, sizeof(Section) * section_cap);
    }
    Section *s = &sections[section_count++];
    s->name = malloc(len + 1);
    memcpy(s->name, name, len);
    s->name[len] = '\0';
    s->entries = NULL;
    s->cap = 0;
    s->count = 0;
    return s;
}

static void set_entry(Section *s, const char *key, size_t klen, const char *val, size_t vlen) {
    for (int i = 0; i < s->count; i++) {
        if (s->entries[i].used && strlen(s->entries[i].key) == klen &&
            memcmp(s->entries[i].key, key, klen) == 0) {
            free(s->entries[i].value);
            s->entries[i].value = malloc(vlen + 1);
            memcpy(s->entries[i].value, val, vlen);
            s->entries[i].value[vlen] = '\0';
            return;
        }
    }
    if (s->count == s->cap) {
        s->cap = s->cap ? s->cap * 2 : 8;
        s->entries = realloc(s->entries, sizeof(Entry) * s->cap);
    }
    Entry *e = &s->entries[s->count++];
    e->key = malloc(klen + 1);
    memcpy(e->key, key, klen);
    e->key[klen] = '\0';
    e->value = malloc(vlen + 1);
    memcpy(e->value, val, vlen);
    e->value[vlen] = '\0';
    e->used = 1;
}

static const char *get_entry(Section *s, const char *key, size_t klen) {
    for (int i = 0; i < s->count; i++) {
        if (s->entries[i].used && strlen(s->entries[i].key) == klen &&
            memcmp(s->entries[i].key, key, klen) == 0)
            return s->entries[i].value;
    }
    return NULL;
}

static int cmp_entry(const void *a, const void *b) {
    const Entry *ea = (const Entry *)a;
    const Entry *eb = (const Entry *)b;
    return strcmp(ea->key, eb->key);
}

int main(void) {
    char *line = NULL;
    size_t linecap = 0;
    ssize_t linelen;
    int lineno = 0;
    int in_queries = 0;
    Section *current = NULL;

    while ((linelen = getline(&line, &linecap, stdin)) != -1) {
        lineno++;
        /* strip trailing newline / CR */
        size_t len = (size_t)linelen;
        while (len > 0 && (line[len-1] == '\n' || line[len-1] == '\r')) len--;

        if (!in_queries) {
            /* check for --- separator: exact line */
            if (len == 3 && memcmp(line, "---", 3) == 0) {
                in_queries = 1;
                continue;
            }

            size_t start = 0, end = len;
            trim_range(line, &start, &end);

            if (start == end) continue; /* empty */

            char first = line[start];
            if (first == ';' || first == '#') continue;

            if (first == '[') {
                /* section header: trimmed line is [name] */
                /* find closing ] at end */
                if (end - start < 2 || line[end-1] != ']') {
                    printf("ERR %d\n", lineno);
                    goto done;
                }
                size_t nstart = start + 1, nend = end - 1;
                trim_range(line, &nstart, &nend);
                if (!valid_name(line + nstart, nend - nstart)) {
                    printf("ERR %d\n", lineno);
                    goto done;
                }
                current = find_section(line + nstart, nend - nstart);
                if (!current)
                    current = add_section(line + nstart, nend - nstart);
                continue;
            }

            /* entry: contains '=' */
            char *eq = memchr(line + start, '=', end - start);
            if (!eq) {
                printf("ERR %d\n", lineno);
                goto done;
            }
            if (!current) {
                printf("ERR %d\n", lineno);
                goto done;
            }
            size_t kstart = start, kend = (size_t)(eq - line);
            trim_range(line, &kstart, &kend);
            size_t vstart = (size_t)(eq - line) + 1, vend = end;
            trim_range(line, &vstart, &vend);
            if (!valid_name(line + kstart, kend - kstart)) {
                printf("ERR %d\n", lineno);
                goto done;
            }
            set_entry(current, line + kstart, kend - kstart,
                      line + vstart, vend - vstart);
        } else {
            /* query line */
            if (len == 0) continue;
            /* tokens separated by one space */
            char *p = line;
            char *sp1 = memchr(p, ' ', len);
            if (!sp1) continue;
            size_t cmdlen = (size_t)(sp1 - p);
            char *rest = sp1 + 1;
            size_t restlen = len - cmdlen - 1;

            if (cmdlen == 3 && memcmp(p, "GET", 3) == 0) {
                char *sp2 = memchr(rest, ' ', restlen);
                if (!sp2) continue;
                size_t slen = (size_t)(sp2 - rest);
                char *key = sp2 + 1;
                size_t klen = restlen - slen - 1;
                Section *s = find_section(rest, slen);
                if (!s) {
                    printf("MISSING\n");
                } else {
                    const char *v = get_entry(s, key, klen);
                    if (!v) printf("MISSING\n");
                    else printf("%s\n", v);
                }
            } else if (cmdlen == 4 && memcmp(p, "KEYS", 4) == 0) {
                Section *s = find_section(rest, restlen);
                if (!s) {
                    printf("MISSING\n");
                } else if (s->count == 0) {
                    printf("(none)\n");
                } else {
                    qsort(s->entries, s->count, sizeof(Entry), cmp_entry);
                    for (int i = 0; i < s->count; i++) {
                        if (i) printf(" ");
                        printf("%s", s->entries[i].key);
                    }
                    printf("\n");
                }
            }
        }
    }

done:
    free(line);
    for (int i = 0; i < section_count; i++) {
        free(sections[i].name);
        for (int j = 0; j < sections[i].count; j++) {
            free(sections[i].entries[j].key);
            free(sections[i].entries[j].value);
        }
        free(sections[i].entries);
    }
    free(sections);
    return 0;
}
