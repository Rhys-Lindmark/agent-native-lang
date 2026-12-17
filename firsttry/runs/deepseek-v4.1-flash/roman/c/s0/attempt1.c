#include <stdio.h>
#include <string.h>
#include <stdlib.h>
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

/* returns value or -1 if invalid */
static int from_roman(const char *s) {
    int len = (int)strlen(s);
    if (len == 0) return -1;
    for (int i = 0; i < len; i++) {
        if (s[i] < 'A' || s[i] > 'Z') return -1;
    }
    int total = 0;
    int i = 0;
    for (int k = 0; k < 13; k++) {
        int sl = (int)strlen(syms[k]);
        while (i + sl <= len && strncmp(s + i, syms[k], sl) == 0) {
            total += vals[k];
            i += sl;
        }
    }
    if (i != len) return -1;
    if (total < 1 || total > 3999) return -1;
    /* verify canonical */
    char buf[32];
    to_roman(total, buf);
    if (strcmp(buf, s) != 0) return -1;
    return total;
}

static int parse_int(const char *s) {
    int len = (int)strlen(s);
    if (len == 0) return -1;
    if (s[0] == '0') return -1;
    for (int i = 0; i < len; i++) {
        if (s[i] < '0' || s[i] > '9') return -1;
    }
    long v = 0;
    for (int i = 0; i < len; i++) {
        v = v * 10 + (s[i] - '0');
        if (v > 100000) return -1;
    }
    if (v < 1 || v > 3999) return -1;
    return (int)v;
}

/* split line into tokens by single spaces; returns count */
static int split(char *line, char **tok, int max) {
    int n = 0;
    char *p = line;
    while (*p && n < max) {
        while (*p == ' ') p++;
        if (!*p) break;
        tok[n++] = p;
        while (*p && *p != ' ') p++;
        if (*p) { *p = '\0'; p++; }
    }
    return n;
}

int main(void) {
    char line[4096];
    while (fgets(line, sizeof(line), stdin)) {
        size_t L = strlen(line);
        while (L > 0 && (line[L-1] == '\n' || line[L-1] == '\r')) line[--L] = '\0';
        /* blank line: skip */
        int allspace = 1;
        for (size_t i = 0; i < L; i++) if (line[i] != ' ') { allspace = 0; break; }
        if (allspace) continue;

        char *tok[8];
        int n = split(line, tok, 8);

        if (n == 2 && strcmp(tok[0], "toroman") == 0) {
            int v = parse_int(tok[1]);
            if (v < 0) { printf("ERR\n"); continue; }
            char out[32];
            to_roman(v, out);
            printf("%s\n", out);
        } else if (n == 2 && strcmp(tok[0], "fromroman") == 0) {
            int v = from_roman(tok[1]);
            if (v < 0) { printf("ERR\n"); continue; }
            printf("%d\n", v);
        } else if (n == 3 && strcmp(tok[0], "add") == 0) {
            int a = from_roman(tok[1]);
            int b = from_roman(tok[2]);
            if (a < 0 || b < 0) { printf("ERR\n"); continue; }
            int sum = a + b;
            if (sum < 1 || sum > 3999) { printf("ERR\n"); continue; }
            char out[32];
            to_roman(sum, out);
            printf("%s\n", out);
        } else {
            printf("ERR\n");
        }
    }
    return 0;
}
