#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>
#include <stdint.h>

static int parse_base(const char *s, int *out) {
    if (!s || !*s) return 0;
    if (s[0] == '0' && s[1] != '\0') return 0; // leading zero
    if (s[0] == '+' || s[0] == '-') return 0;
    int v = 0;
    for (const char *p = s; *p; p++) {
        if (*p < '0' || *p > '9') return 0;
        v = v * 10 + (*p - '0');
        if (v > 36) return 0; // early cap
    }
    if (v < 2 || v > 36) return 0;
    *out = v;
    return 1;
}

static int digit_value(int c) {
    if (c >= '0' && c <= '9') return c - '0';
    if (c >= 'a' && c <= 'z') return c - 'a' + 10;
    if (c >= 'A' && c <= 'Z') return c - 'A' + 10;
    return -1;
}

static void print_base(unsigned long long v, int base, char *out) {
    if (v == 0) {
        out[0] = '0';
        out[1] = '\0';
        return;
    }
    char tmp[80];
    int n = 0;
    while (v > 0) {
        int d = (int)(v % (unsigned long long)base);
        tmp[n++] = (char)(d < 10 ? '0' + d : 'a' + (d - 10));
        v /= (unsigned long long)base;
    }
    int i;
    for (i = 0; i < n; i++) out[i] = tmp[n - 1 - i];
    out[n] = '\0';
}

int main(void) {
    char *line = NULL;
    size_t cap = 0;
    ssize_t len;

    while ((len = getline(&line, &cap, stdin)) != -1) {
        // strip trailing newline
        if (len > 0 && line[len - 1] == '\n') {
            line[--len] = '\0';
        }
        // empty line -> ERR (task says non-empty lines are input, but be safe)
        if (len == 0) {
            puts("ERR");
            continue;
        }

        // split into exactly three tokens by single spaces
        // find spaces
        char *tokens[4];
        int nt = 0;
        char *p = line;
        int bad = 0;
        // We must have exactly 3 tokens separated by single spaces, no extra
        // spaces, no leading/trailing spaces.
        if (*p == ' ' || *(p + len - 1) == ' ') bad = 1;
        if (!bad) {
            char *start = p;
            while (*p) {
                if (*p == ' ') {
                    if (p == start) { bad = 1; break; } // double space
                    if (nt < 3) tokens[nt] = start;
                    nt++;
                    *p = '\0';
                    start = p + 1;
                }
                p++;
            }
            if (!bad) {
                if (nt != 2) bad = 1; // after loop, nt counts spaces; 2 spaces -> 3 tokens
                else {
                    tokens[2] = start;
                    if (*start == '\0') bad = 1;
                }
            }
        }
        if (bad) {
            puts("ERR");
            continue;
        }

        int F, T;
        if (!parse_base(tokens[0], &F) || !parse_base(tokens[1], &T)) {
            puts("ERR");
            continue;
        }

        const char *D = tokens[2];
        if (*D == '\0') {
            puts("ERR");
            continue;
        }

        // validate digits first
        int valid = 1;
        for (const char *q = D; *q; q++) {
            int dv = digit_value((unsigned char)*q);
            if (dv < 0 || dv >= F) { valid = 0; break; }
        }
        if (!valid) {
            puts("ERR");
            continue;
        }

        // convert with overflow check (>= 2^64)
        unsigned long long val = 0;
        int overflow = 0;
        for (const char *q = D; *q; q++) {
            int dv = digit_value((unsigned char)*q);
            // check val * F + dv >= 2^64
            if (val > (UINT64_MAX - (unsigned long long)dv) / (unsigned long long)F) {
                overflow = 1;
                break;
            }
            val = val * (unsigned long long)F + (unsigned long long)dv;
        }
        if (overflow) {
            puts("OVERFLOW");
            continue;
        }

        char out[80];
        print_base(val, T, out);
        puts(out);
    }

    free(line);
    return 0;
}
