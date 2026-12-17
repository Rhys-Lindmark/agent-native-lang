#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>

typedef struct { char *key; char *val; } Entry;
typedef struct { char *name; Entry *entries; int n, cap; } Section;
typedef struct { Section *secs; int n, cap; } Config;

static int valid_name(const char *s) {
    if (!*s) return 0;
    for (; *s; s++) {
        unsigned char c = (unsigned char)*s;
        if (!( (c>='A'&&c<='Z') || (c>='a'&&c<='z') || (c>='0'&&c<='9') || c=='_' || c=='.' || c=='-' ))
            return 0;
    }
    return 1;
}

static char *trim(char *s) {
    while (*s && (*s==' '||*s=='\t')) s++;
    char *e = s + strlen(s);
    while (e>s && (e[-1]==' '||e[-1]=='\t')) e--;
    *e = 0;
    return s;
}

static Section *find_section(Config *c, const char *name) {
    for (int i=0;i<c->n;i++) if (!strcmp(c->secs[i].name, name)) return &c->secs[i];
    return NULL;
}

static Section *add_section(Config *c, const char *name) {
    if (c->n == c->cap) {
        c->cap = c->cap? c->cap*2 : 8;
        c->secs = realloc(c->secs, sizeof(Section)*c->cap);
    }
    Section *s = &c->secs[c->n++];
    s->name = strdup(name);
    s->entries = NULL; s->n = 0; s->cap = 0;
    return s;
}

static void set_entry(Section *s, const char *key, const char *val) {
    for (int i=0;i<s->n;i++) if (!strcmp(s->entries[i].key, key)) {
        free(s->entries[i].val); s->entries[i].val = strdup(val); return;
    }
    if (s->n == s->cap) {
        s->cap = s->cap? s->cap*2 : 8;
        s->entries = realloc(s->entries, sizeof(Entry)*s->cap);
    }
    s->entries[s->n].key = strdup(key);
    s->entries[s->n].val = strdup(val);
    s->n++;
}

static const char *get_entry(Section *s, const char *key) {
    for (int i=0;i<s->n;i++) if (!strcmp(s->entries[i].key, key)) return s->entries[i].val;
    return NULL;
}

static int cmp_entry(const void *a, const void *b) {
    return strcmp(((const Entry*)a)->key, ((const Entry*)b)->key);
}

int main(void) {
    Config cfg = {0};
    char *line = NULL;
    size_t cap = 0;
    ssize_t len;
    long lineno = 0;
    int in_queries = 0;
    Section *cur = NULL;
    int error = 0;

    while ((len = getline(&line, &cap, stdin)) != -1) {
        lineno++;
        /* strip trailing newline */
        while (len>0 && (line[len-1]=='\n' || line[len-1]=='\r')) line[--len]=0;

        if (!in_queries) {
            if (!strcmp(line, "---")) { in_queries = 1; continue; }

            char *t = trim(line);
            if (!*t) continue;
            if (*t==';' || *t=='#') continue;

            if (*t=='[') {
                char *close = strchr(t, ']');
                if (!close) { printf("ERR %ld\n", lineno); error=1; break; }
                /* after ] must be only whitespace */
                char *after = close+1;
                while (*after && (*after==' '||*after=='\t')) after++;
                if (*after) { printf("ERR %ld\n", lineno); error=1; break; }
                char *name = t+1;
                *close = 0;
                name = trim(name);
                if (!valid_name(name)) { printf("ERR %ld\n", lineno); error=1; break; }
                Section *s = find_section(&cfg, name);
                if (!s) s = add_section(&cfg, name);
                cur = s;
                continue;
            }

            char *eq = strchr(t, '=');
            if (!eq) { printf("ERR %ld\n", lineno); error=1; break; }
            *eq = 0;
            char *key = trim(t);
            char *val = trim(eq+1);
            if (!valid_name(key)) { printf("ERR %ld\n", lineno); error=1; break; }
            if (!cur) { printf("ERR %ld\n", lineno); error=1; break; }
            set_entry(cur, key, val);
        } else {
            /* query line */
            char *p = line;
            /* tokenize by single spaces */
            char *tok1 = p;
            char *sp1 = strchr(p, ' ');
            if (!sp1) continue;
            *sp1 = 0;
            char *tok2 = sp1+1;
            char *sp2 = strchr(tok2, ' ');
            char *tok3 = NULL;
            if (sp2) { *sp2 = 0; tok3 = sp2+1; }

            if (!strcmp(tok1, "GET")) {
                Section *s = find_section(&cfg, tok2);
                if (!s) { printf("MISSING\n"); continue; }
                const char *v = get_entry(s, tok3);
                if (!v) printf("MISSING\n");
                else printf("%s\n", v);
            } else if (!strcmp(tok1, "KEYS")) {
                Section *s = find_section(&cfg, tok2);
                if (!s) { printf("MISSING\n"); continue; }
                if (s->n == 0) { printf("(none)\n"); continue; }
                qsort(s->entries, s->n, sizeof(Entry), cmp_entry);
                for (int i=0;i<s->n;i++) {
                    if (i) printf(" ");
                    printf("%s", s->entries[i].key);
                }
                printf("\n");
            }
        }
    }

    (void)error;
    free(line);
    return 0;
}
