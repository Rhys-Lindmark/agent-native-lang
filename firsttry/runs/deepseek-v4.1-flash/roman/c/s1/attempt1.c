#include <stdio.h>
#include <string.h>
#include <ctype.h>

static const int vals[] = {1000,900,500,400,100,90,50,40,10,9,5,4,1};
static const char *syms[] = {"M","CM","D","CD","C","XC","L","XL","X","IX","V","IV","I"};

static void to_roman(int n, char *out) {
    out[0] = '\0';
    for (int i = 0; i < 13; i++) {
        while (n >= vals[i]) {
            strcat(out, syms[i]);
            n -= vals[i];
        }
    }
}

static int from_roman(const char *s, int *ok) {
    *ok = 0;
    int len = (int)strlen(s);
    if (len == 0) return 0;
    int total = 0;
    int i = 0;
    for (int k = 0; k < 13; k++) {
        int sl = (int)strlen(syms[k]);
        while (i + sl <= len && strncmp(s + i, syms[k], sl) == 0) {
            total += vals[k];
            i += sl;
        }
    }
    if (i != len) return 0;
    if (total < 1 || total > 3999) return 0;
    char buf[32];
    to_roman(total, buf);
    if (strcmp(buf, s) != 0) return 0;
    *ok = 1;
    return total;
}

static int parse_uint(const char *s, int *out) {
    if (!*s) return 0;
    if (s[0] == '0') return 0;
    long v = 0;
    for (const char *p = s; *p; p++) {
        if (!isdigit((unsigned char)*p)) return 0;
        v = v * 10 + (*p - '0');
        if (v > 100000) return 0;
    }
    if (v < 1 || v > 3999) return 0;
    *out = (int)v;
    return 1;
}

int main(void) {
    char line[4096];
    while (fgets(line, sizeof line, stdin)) {
        size_t len = strlen(line);
        while (len > 0 && (line[len-1] == '\n' || line[len-1] == '\r')) line[--len] = '\0';
        /* skip blank lines */
        int blank = 1;
        for (size_t i = 0; i < len; i++) if (!isspace((unsigned char)line[i])) { blank = 0; break; }
        if (blank) continue;

        /* tokenize by single spaces */
        char *tok[8];
        int nt = 0;
        char *p = line;
        int bad = 0;
        while (*p) {
            if (nt >= 8) { bad = 1; break; }
            tok[nt++] = p;
            while (*p && *p != ' ') p++;
            if (*p == ' ') { *p = '\0'; p++; if (*p == '\0') { bad = 1; break; } }
        }
        if (bad) { printf("ERR\n"); continue; }

        if (nt == 2 && strcmp(tok[0], "toroman") == 0) {
            int n;
            if (parse_uint(tok[1], &n)) {
                char buf[32];
                to_roman(n, buf);
                printf("%s\n", buf);
            } else printf("ERR\n");
        } else if (nt == 2 && strcmp(tok[0], "fromroman") == 0) {
            int ok;
            int v = from_roman(tok[1], &ok);
            if (ok) printf("%d\n", v);
            else printf("ERR\n");
        } else if (nt == 3 && strcmp(tok[0], "add") == 0) {
            int ok1, ok2;
            int a = from_roman(tok[1], &ok1);
            int b = from_roman(tok[2], &ok2);
            if (ok1 && ok2) {
                int s = a + b;
                if (s >= 1 && s <= 3999) {
                    char buf[32];
                    to_roman(s, buf);
                    printf("%s\n", buf);
                } else printf("ERR\n");
            } else printf("ERR\n");
        } else {
            printf("ERR\n");
        }
    }
    return 0;
}
