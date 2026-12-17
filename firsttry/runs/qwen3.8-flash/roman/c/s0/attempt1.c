#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>

static const struct { int val; const char *sym; } roman_table[] = {
    {1000, "M"}, {900, "CM"}, {500, "D"}, {400, "CD"},
    {100,  "C"}, {90,  "XC"}, {50,  "L"}, {40,  "XL"},
    {10,   "X"}, {9,   "IX"}, {5,   "V"}, {4,   "IV"},
    {1,    "I"}
};

static void to_roman(int n, char *buf) {
    buf[0] = '\0';
    for (int i = 0; i < 13 && n > 0; i++) {
        while (n >= roman_table[i].val) {
            strcat(buf, roman_table[i].sym);
            n -= roman_table[i].val;
        }
    }
}

static int from_roman(const char *s) {
    if (!s || !*s) return -1;
    int total = 0;
    int prev = 0;
    for (const char *p = s; *p; p++) {
        int v;
        switch (*p) {
            case 'I': v = 1; break;
            case 'V': v = 5; break;
            case 'X': v = 10; break;
            case 'L': v = 50; break;
            case 'C': v = 100; break;
            case 'D': v = 500; break;
            case 'M': v = 1000; break;
            default: return -1;
        }
        if (prev != 0 && v > prev) {
            /* subtractive form */
            total += v - 2 * prev;
            prev = v;
        } else {
            total += v;
            prev = v;
        }
    }
    if (total < 1 || total > 3999) return -1;
    /* Verify canonical form */
    char canon[64];
    to_roman(total, canon);
    if (strcmp(canon, s) != 0) return -1;
    return total;
}

int main(void) {
    char line[1024];
    while (fgets(line, sizeof(line), stdin)) {
        /* Remove trailing newline/carriage return */
        size_t len = strlen(line);
        while (len > 0 && (line[len-1] == '\n' || line[len-1] == '\r')) {
            line[--len] = '\0';
        }
        /* Skip blank lines */
        int all_blank = 1;
        for (size_t i = 0; i < len; i++) {
            if (!isspace((unsigned char)line[i])) { all_blank = 0; break; }
        }
        if (all_blank) continue;

        /* Parse tokens separated by single spaces. We use sscanf with %s which skips whitespace, but the spec says single spaces. Let's split manually or use strtok. Since tokens are separated by single spaces, we can parse carefully. */
        char cmd[64], arg1[64], arg2[64];
        cmd[0] = arg1[0] = arg2[0] = '\0';

        /* Simple tokenizer: split on space */
        int ntok = 0;
        char *saveptr = NULL;
        char tmp[1024];
        strncpy(tmp, line, sizeof(tmp)-1);
        tmp[sizeof(tmp)-1] = '\0';
        char *tok = strtok_r(tmp, " ", &saveptr);
        if (tok) {
            strncpy(cmd, tok, sizeof(cmd)-1);
            cmd[sizeof(cmd)-1] = '\0';
            ntok++;
            tok = strtok_r(NULL, " ", &saveptr);
            if (tok) {
                strncpy(arg1, tok, sizeof(arg1)-1);
                arg1[sizeof(arg1)-1] = '\0';
                ntok++;
                tok = strtok_r(NULL, " ", &saveptr);
                if (tok) {
                    strncpy(arg2, tok, sizeof(arg2)-1);
                    arg2[sizeof(arg2)-1] = '\0';
                    ntok++;
                }
            }
        }

        if (ntok == 2 && strcmp(cmd, "toroman") == 0) {
            /* Validate N: decimal integer, no sign, no leading zero */
            const char *s = arg1;
            if (*s == '\0') { printf("ERR\n"); continue; }
            int valid = 1;
            for (const char *p = s; *p; p++) {
                if (!isdigit((unsigned char)*p)) { valid = 0; break; }
            }
            if (!valid) { printf("ERR\n"); continue; }
            if (s[0] == '0' && s[1] != '\0') { printf("ERR\n"); continue; }
            long val = strtol(s, NULL, 10);
            if (val < 1 || val > 3999) { printf("ERR\n"); continue; }
            char out[64];
            to_roman((int)val, out);
            printf("%s\n", out);
        } else if (ntok == 2 && strcmp(cmd, "fromroman") == 0) {
            int val = from_roman(arg1);
            if (val < 0) { printf("ERR\n"); continue; }
            printf("%d\n", val);
        } else if (ntok == 3 && strcmp(cmd, "add") == 0) {
            int a = from_roman(arg1);
            int b = from_roman(arg2);
            if (a < 0 || b < 0) { printf("ERR\n"); continue; }
            int sum = a + b;
            if (sum < 1 || sum > 3999) { printf("ERR\n"); continue; }
            char out[64];
            to_roman(sum, out);
            printf("%s\n", out);
        } else {
            printf("ERR\n");
        }
    }
    return 0;
}
