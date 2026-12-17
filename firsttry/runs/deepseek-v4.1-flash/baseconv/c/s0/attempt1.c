#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>
#include <stdint.h>
#include <inttypes.h>

static int parse_base(const char *s, int *base) {
    if (!s || !*s) return 0;
    // no sign, no leading zeros (except single "0" not allowed since base 2..36)
    if (s[0] == '0') return 0;
    for (const char *p = s; *p; p++) {
        if (*p < '0' || *p > '9') return 0;
    }
    // parse into long long carefully
    long long v = 0;
    for (const char *p = s; *p; p++) {
        v = v * 10 + (*p - '0');
        if (v > 36) return 0;
    }
    if (v < 2 || v > 36) return 0;
    *base = (int)v;
    return 1;
}

static int digit_val(int c) {
    if (c >= '0' && c <= '9') return c - '0';
    if (c >= 'a' && c <= 'z') return c - 'a' + 10;
    if (c >= 'A' && c <= 'Z') return c - 'A' + 10;
    return -1;
}

int main(void) {
    char *line = NULL;
    size_t cap = 0;
    ssize_t len;

    while ((len = getline(&line, &cap, stdin)) != -1) {
        // strip trailing newline (and possible \r)
        while (len > 0 && (line[len-1] == '\n' || line[len-1] == '\r')) {
            line[--len] = '\0';
        }

        // tokenize by single spaces: exactly three tokens, no empty tokens
        // We'll manually split and validate "single space" separation.
        char *tokens[4] = {0};
        int ntok = 0;
        char *p = line;
        int ok = 1;

        if (*p == '\0') {
            // empty line -> ERR
            printf("ERR\n");
            continue;
        }

        while (1) {
            if (ntok >= 3) { ok = 0; break; }
            tokens[ntok++] = p;
            // find next space or end
            while (*p && *p != ' ') p++;
            if (*p == ' ') {
                *p = '\0';
                p++;
                if (*p == '\0') { ok = 0; break; } // trailing space
                if (*p == ' ') { ok = 0; break; } // double space
            } else {
                break;
            }
        }
        if (!ok || ntok != 3) {
            printf("ERR\n");
            continue;
        }

        int F, T;
        if (!parse_base(tokens[0], &F) || !parse_base(tokens[1], &T)) {
            printf("ERR\n");
            continue;
        }

        const char *D = tokens[2];
        if (*D == '\0') {
            printf("ERR\n");
            continue;
        }

        // Validate all digits in base F first
        int valid = 1;
        for (const char *q = D; *q; q++) {
            int dv = digit_val((unsigned char)*q);
            if (dv < 0 || dv >= F) { valid = 0; break; }
        }
        if (!valid) {
            printf("ERR\n");
            continue;
        }

        // Now compute value with overflow detection at 2^64
        // Use unsigned __int128 for accumulation check
        unsigned __int128 val = 0;
        const unsigned __int128 LIMIT = ((unsigned __int128)1) << 64;
        int overflow = 0;
        for (const char *q = D; *q; q++) {
            int dv = digit_val((unsigned char)*q);
            val = val * (unsigned) F + (unsigned) dv;
            if (val >= LIMIT) { overflow = 1; break; }
        }

        if (overflow) {
            printf("OVERFLOW\n");
            continue;
        }

        uint64_t v = (uint64_t)val;
        if (v == 0) {
            printf("0\n");
            continue;
        }

        char out[128];
        int pos = 0;
        while (v > 0) {
            int d = (int)(v % (unsigned) T);
            out[pos++] = (d < 10) ? ('0' + d) : ('a' + d - 10);
            v /= (unsigned) T;
        }
        // reverse
        for (int i = 0; i < pos / 2; i++) {
            char tmp = out[i];
            out[i] = out[pos - 1 - i];
            out[pos - 1 - i] = tmp;
        }
        out[pos] = '\0';
        printf("%s\n", out);
    }

    free(line);
    return 0;
}
