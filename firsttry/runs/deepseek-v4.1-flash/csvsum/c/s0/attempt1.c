#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>

typedef struct {
    char **fields;
    int nfields;
} Record;

static char *read_all(FILE *f) {
    size_t cap = 1 << 16, len = 0;
    char *buf = malloc(cap);
    if (!buf) return NULL;
    int c;
    while ((c = fgetc(f)) != EOF) {
        if (len + 1 >= cap) {
            cap *= 2;
            char *nb = realloc(buf, cap);
            if (!nb) { free(buf); return NULL; }
            buf = nb;
        }
        buf[len++] = (char)c;
    }
    buf[len] = '\0';
    return buf;
}

/* Parse the CSV text into records. Returns 0 on success, -1 on error. */
static int parse(const char *s, Record **out, int *nrec_out) {
    int nrec = 0, cap = 16;
    Record *recs = malloc(sizeof(Record) * cap);
    if (!recs) return -1;
    const char *p = s;
    while (1) {
        /* parse one record starting at p */
        char **fields = NULL;
        int nf = 0, fcap = 8;
        fields = malloc(sizeof(char*) * fcap);
        if (!fields) { for (int i=0;i<nrec;i++){for(int j=0;j<recs[i].nfields;j++)free(recs[i].fields[j]);free(recs[i].fields);} free(recs); return -1; }
        int empty_line = 1;
        while (1) {
            /* parse one field */
            char *val = NULL;
            size_t vlen = 0, vcap = 16;
            val = malloc(vcap);
            if (!val) { for(int j=0;j<nf;j++)free(fields[j]); free(fields); for (int i=0;i<nrec;i++){for(int j=0;j<recs[i].nfields;j++)free(recs[i].fields[j]);free(recs[i].fields);} free(recs); return -1; }
            if (*p == '"') {
                empty_line = 0;
                p++;
                while (1) {
                    if (*p == '\0') {
                        /* unclosed quote */
                        free(val);
                        for(int j=0;j<nf;j++)free(fields[j]); free(fields);
                        for (int i=0;i<nrec;i++){for(int j=0;j<recs[i].nfields;j++)free(recs[i].fields[j]);free(recs[i].fields);} free(recs);
                        return -1;
                    }
                    if (*p == '"') {
                        if (p[1] == '"') {
                            if (vlen + 1 >= vcap) { vcap *= 2; char *nv = realloc(val, vcap); if(!nv){free(val);for(int j=0;j<nf;j++)free(fields[j]);free(fields);for(int i=0;i<nrec;i++){for(int j=0;j<recs[i].nfields;j++)free(recs[i].fields[j]);free(recs[i].fields);}free(recs);return -1;} val = nv; }
                            val[vlen++] = '"';
                            p += 2;
                        } else {
                            p++;
                            break;
                        }
                    } else {
                        if (vlen + 1 >= vcap) { vcap *= 2; char *nv = realloc(val, vcap); if(!nv){free(val);for(int j=0;j<nf;j++)free(fields[j]);free(fields);for(int i=0;i<nrec;i++){for(int j=0;j<recs[i].nfields;j++)free(recs[i].fields[j]);free(recs[i].fields);}free(recs);return -1;} val = nv; }
                        val[vlen++] = *p;
                        p++;
                    }
                }
                if (*p != ',' && *p != '\n' && *p != '\0') {
                    free(val);
                    for(int j=0;j<nf;j++)free(fields[j]); free(fields);
                    for (int i=0;i<nrec;i++){for(int j=0;j<recs[i].nfields;j++)free(recs[i].fields[j]);free(recs[i].fields);} free(recs);
                    return -1;
                }
            } else {
                empty_line = 0;
                while (*p != ',' && *p != '\n' && *p != '\0') {
                    if (*p == '"') {
                        free(val);
                        for(int j=0;j<nf;j++)free(fields[j]); free(fields);
                        for (int i=0;i<nrec;i++){for(int j=0;j<recs[i].nfields;j++)free(recs[i].fields[j]);free(recs[i].fields);} free(recs);
                        return -1;
                    }
                    if (vlen + 1 >= vcap) { vcap *= 2; char *nv = realloc(val, vcap); if(!nv){free(val);for(int j=0;j<nf;j++)free(fields[j]);free(fields);for(int i=0;i<nrec;i++){for(int j=0;j<recs[i].nfields;j++)free(recs[i].fields[j]);free(recs[i].fields);}free(recs);return -1;} val = nv; }
                    val[vlen++] = *p;
                    p++;
                }
            }
            val[vlen] = '\0';
            /* add field */
            if (nf >= fcap) {
                fcap *= 2;
                char **nfld = realloc(fields, sizeof(char*) * fcap);
                if (!nfld) { free(val); for(int j=0;j<nf;j++)free(fields[j]); free(fields); for (int i=0;i<nrec;i++){for(int j=0;j<recs[i].nfields;j++)free(recs[i].fields[j]);free(recs[i].fields);} free(recs); return -1; }
                fields = nfld;
            }
            fields[nf++] = val;
            if (*p == ',') { p++; continue; }
            /* end of record */
            if (*p == '\n') p++;
            break;
        }
        /* check for empty line: single empty field */
        if (nf == 1 && fields[0][0] == '\0') {
            free(fields[0]);
            free(fields);
            if (*p == '\0') break;
            continue;
        }
        if (nrec >= cap) {
            cap *= 2;
            Record *nr = realloc(recs, sizeof(Record) * cap);
            if (!nr) { for(int j=0;j<nf;j++)free(fields[j]); free(fields); for (int i=0;i<nrec;i++){for(int j=0;j<recs[i].nfields;j++)free(recs[i].fields[j]);free(recs[i].fields);} free(recs); return -1; }
            recs = nr;
        }
        recs[nrec].fields = fields;
        recs[nrec].nfields = nf;
        nrec++;
        if (*p == '\0') break;
    }
    *out = recs;
    *nrec_out = nrec;
    return 0;
}

static int valid_int(const char *s) {
    if (!s || !*s) return 0;
    const char *p = s;
    if (*p == '-') p++;
    if (!isdigit((unsigned char)*p)) return 0;
    while (isdigit((unsigned char)*p)) p++;
    return *p == '\0';
}

int main(void) {
    char *input = read_all(stdin);
    if (!input) { printf("ERR\n"); return 0; }

    /* parse header line: G V */
    char *line_end = input;
    while (*line_end && *line_end != '\n') line_end++;
    size_t hlen = (size_t)(line_end - input);
    char *header_line = malloc(hlen + 1);
    if (!header_line) { free(input); printf("ERR\n"); return 0; }
    memcpy(header_line, input, hlen);
    header_line[hlen] = '\0';

    char *G = NULL, *V = NULL;
    {
        char *sp = strchr(header_line, ' ');
        if (!sp) { free(header_line); free(input); printf("ERR\n"); return 0; }
        /* exactly one space separating: G has no space, V has no space */
        if (strchr(sp + 1, ' ')) { free(header_line); free(input); printf("ERR\n"); return 0; }
        size_t glen = (size_t)(sp - header_line);
        if (glen == 0) { free(header_line); free(input); printf("ERR\n"); return 0; }
        G = malloc(glen + 1);
        if (!G) { free(header_line); free(input); printf("ERR\n"); return 0; }
        memcpy(G, header_line, glen);
        G[glen] = '\0';
        size_t vlen = strlen(sp + 1);
        if (vlen == 0) { free(G); free(header_line); free(input); printf("ERR\n"); return 0; }
        V = malloc(vlen + 1);
        if (!V) { free(G); free(header_line); free(input); printf("ERR\n"); return 0; }
        memcpy(V, sp + 1, vlen);
        V[vlen] = '\0';
    }
    free(header_line);

    /* parse records from the rest */
    const char *rest = (*line_end == '\n') ? line_end + 1 : line_end;
    Record *recs = NULL;
    int nrec = 0;
    if (parse(rest, &recs, &nrec) != 0) {
        free(G); free(V); free(input);
        printf("ERR\n");
        return 0;
    }

    if (nrec == 0) {
        free(G); free(V); free(input);
        /* free recs (empty) */
        free(recs);
        return 0;
    }

    /* header must have distinct names including G and V */
    Record *hdr = &recs[0];
    int gi = -1, vi = -1;
    for (int i = 0; i < hdr->nfields; i++) {
        for (int j = i + 1; j < hdr->nfields; j++) {
            if (strcmp(hdr->fields[i], hdr->fields[j]) == 0) {
                /* duplicate */
                for (int r = 0; r < nrec; r++) {
                    for (int k = 0; k < recs[r].nfields; k++) free(recs[r].fields[k]);
                    free(recs[r].fields);
                }
                free(recs);
                free(G); free(V); free(input);
                printf("ERR\n");
                return 0;
            }
        }
        if (strcmp(hdr->fields[i], G) == 0) gi = i;
        if (strcmp(hdr->fields[i], V) == 0) vi = i;
    }
    if (gi < 0 || vi < 0) {
        for (int r = 0; r < nrec; r++) {
            for (int k = 0; k < recs[r].nfields; k++) free(recs[r].fields[k]);
            free(recs[r].fields);
        }
        free(recs);
        free(G); free(V); free(input);
        printf("ERR\n");
        return 0;
    }

    int ncols = hdr->nfields;

    /* validate data records */
    for (int r = 1; r < nrec; r++) {
        if (recs[r].nfields != ncols) {
            for (int rr = 0; rr < nrec; rr++) {
                for (int k = 0; k < recs[rr].nfields; k++) free(recs[rr].fields[k]);
                free(recs[rr].fields);
            }
            free(recs);
            free(G); free(V); free(input);
            printf("ERR\n");
            return 0;
        }
        if (!valid_int(recs[r].fields[vi])) {
            for (int rr = 0; rr < nrec; rr++) {
                for (int k = 0; k < recs[rr].nfields; k++) free(recs[rr].fields[k]);
                free(recs[rr].fields);
            }
            free(recs);
            free(G); free(V); free(input);
            printf("ERR\n");
            return 0;
        }
    }

    /* aggregate */
    typedef struct { char *key; long long sum; } Agg;
    int acap = 16, an = 0;
    Agg *aggs = malloc(sizeof(Agg) * acap);
    if (!aggs) {
        for (int rr = 0; rr < nrec; rr++) {
            for (int k = 0; k < recs[rr].nfields; k++) free(recs[rr].fields[k]);
            free(recs[rr].fields);
        }
        free(recs);
        free(G); free(V); free(input);
        printf("ERR\n");
        return 0;
    }
    for (int r = 1; r < nrec; r++) {
        char *key = recs[r].fields[gi];
        long long val = strtoll(recs[r].fields[vi], NULL, 10);
        int found = -1;
        for (int i = 0; i < an; i++) {
            if (strcmp(aggs[i].key, key) == 0) { found = i; break; }
        }
        if (found < 0) {
            if (an >= acap) {
                acap *= 2;
                Agg *na = realloc(aggs, sizeof(Agg) * acap);
                if (!na) {
                    for (int rr = 0; rr < nrec; rr++) {
                        for (int k = 0; k < recs[rr].nfields; k++) free(recs[rr].fields[k]);
                        free(recs[rr].fields);
                    }
                    free(recs);
                    for (int i=0;i<an;i++) free(aggs[i].key);
                    free(aggs);
                    free(G); free(V); free(input);
                    printf("ERR\n");
                    return 0;
                }
                aggs = na;
            }
            size_t kl = strlen(key);
            char *kc = malloc(kl + 1);
            if (!kc) {
                for (int rr = 0; rr < nrec; rr++) {
                    for (int k = 0; k < recs[rr].nfields; k++) free(recs[rr].fields[k]);
                    free(recs[rr].fields);
                }
                free(recs);
                for (int i=0;i<an;i++) free(aggs[i].key);
                free(aggs);
                free(G); free(V); free(input);
                printf("ERR\n");
                return 0;
            }
            memcpy(kc, key, kl); kc[kl] = '\0';
            aggs[an].key = kc;
            aggs[an].sum = val;
            an++;
        } else {
            aggs[found].sum += val;
        }
    }

    /* sort by key bytes ascending */
    for (int i = 1; i < an; i++) {
        Agg tmp = aggs[i];
        int j = i - 1;
        while (j >= 0 && strcmp(aggs[j].key, tmp.key) > 0) {
            aggs[j + 1] = aggs[j];
            j--;
        }
        aggs[j + 1] = tmp;
    }

    for (int i = 0; i < an; i++) {
        printf("%s\t%lld\n", aggs[i].key, aggs[i].sum);
    }

    /* cleanup */
    for (int i = 0; i < an; i++) free(aggs[i].key);
    free(aggs);
    for (int rr = 0; rr < nrec; rr++) {
        for (int k = 0; k < recs[rr].nfields; k++) free(recs[rr].fields[k]);
        free(recs[rr].fields);
    }
    free(recs);
    free(G); free(V); free(input);
    return 0;
}
