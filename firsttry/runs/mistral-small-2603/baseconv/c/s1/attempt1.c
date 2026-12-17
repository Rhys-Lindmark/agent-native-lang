#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>
#include <stdint.h>
#include <errno.h>
#include <math.h>

#define ERR "ERR"
#define OVERFLOW "OVERFLOW"
#define MAX_BASE 36

static int char_to_val(char c) {
    if (isdigit((unsigned char)c)) return c - '0';
    if (isalpha((unsigned char)c)) return tolower((unsigned char)c) - 'a' + 10;
    return -1;
}

static int validate_base(const char *s) {
    if (s == NULL || *s == '\0') return -1;
    for (const char *p = s; *p; ++p) {
        if (!isdigit((unsigned char)*p)) return -1;
    }
    errno = 0;
    unsigned long val = strtoul(s, NULL, 10);
    if (errno != 0 || val < 2 || val > MAX_BASE) return -1;
    return (int)val;
}

static int validate_input(int base_f, const char *digits) {
    if (digits == NULL || *digits == '\0') return 0;
    for (const char *p = digits; *p; ++p) {
        int v = char_to_val(*p);
        if (v < 0 || v >= base_f) return 0;
    }
    return 1;
}

static int convert_base(const char *digits, int base_f, int base_t) {
    uint64_t val = 0;
    for (const char *p = digits; *p; ++p) {
        int v = char_to_val(*p);
        if (val > (UINT64_MAX - v) / base_f) {
            return -1; // overflow
        }
        val = val * base_f + v;
    }
    return (int)val;
}

static void print_base(uint64_t val, int base_t) {
    if (val == 0) {
        putchar('0');
        return;
    }
    char buf[21];
    int i = sizeof(buf) - 1;
    buf[i] = '\0';
    do {
        int r = val % base_t;
        buf[--i] = (r < 10) ? ('0' + r) : ('a' + r - 10);
        val /= base_t;
    } while (val > 0);
    fputs(buf + i, stdout);
}

int main(void) {
    char *line = NULL;
    size_t len = 0;
    ssize_t nread;
    while ((nread = getline(&line, &len, stdin)) != -1) {
        if (line[nread - 1] == '\n') line[nread - 1] = '\0';

        char *tok1 = strtok(line, " ");
        char *tok2 = strtok(NULL, " ");
        char *tok3 = strtok(NULL, " ");
        if (tok1 == NULL || tok2 == NULL || tok3 == NULL || strtok(NULL, " ") != NULL) {
            puts(ERR);
            continue;
        }

        int base_f = validate_base(tok1);
        int base_t = validate_base(tok2);
        if (base_f == -1 || base_t == -1) {
            puts(ERR);
            continue;
        }

        if (!validate_input(base_f, tok3)) {
            puts(ERR);
            continue;
        }

        int overflow = 0;
        uint64_t val = 0;
        for (const char *p = tok3; *p; ++p) {
            int v = char_to_val(*p);
            if (val > (UINT64_MAX - v) / base_f) {
                overflow = 1;
                break;
            }
            val = val * base_f + v;
        }
        if (overflow) {
            puts(OVERFLOW);
            continue;
        }

        print_base(val, base_t);
        putchar('\n');
    }
    free(line);
    return 0;
}
