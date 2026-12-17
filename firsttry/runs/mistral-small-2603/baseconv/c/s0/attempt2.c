#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>
#include <stdint.h>
#include <errno.h>

int validate_base(const char *s) {
    if (s[0] == '\0') return -1;
    for (int i = 0; s[i]; ++i) {
        if (!isdigit((unsigned char)s[i])) return -1;
    }
    errno = 0;
    char *end;
    unsigned long base = strtoul(s, &end, 10);
    if (errno || *end != '\0') return -1;
    if (base < 2 || base > 36) return -1;
    return (int)base;
}

int char_to_digit(char c) {
    c = tolower((unsigned char)c);
    if (c >= '0' && c <= '9') return c - '0';
    if (c >= 'a' && c <= 'z') return 10 + (c - 'a');
    return -1;
}

void process_line(const char *line) {
    char f_str[4], t_str[4], d_str[65];
    int f, t;
    int n = sscanf(line, "%3s %3s %64s", f_str, t_str, d_str);
    if (n != 3) {
        puts("ERR");
        return;
    }

    f = validate_base(f_str);
    t = validate_base(t_str);
    if (f == -1 || t == -1) {
        puts("ERR");
        return;
    }

    if (d_str[0] == '\0') {
        puts("ERR");
        return;
    }

    uint64_t value = 0;
    for (int i = 0; d_str[i]; ++i) {
        int d = char_to_digit(d_str[i]);
        if (d < 0 || d >= f) {
            puts("ERR");
            return;
        }
        if (value > (UINT64_MAX - d) / f) {
            puts("OVERFLOW");
            return;
        }
        value = value * f + d;
    }

    if (t == 10) {
        printf("%" PRIu64 "\n", value);
    } else {
        char buffer[65];
        int pos = sizeof(buffer) - 1;
        buffer[pos] = '\0';
        uint64_t tmp = value;
        if (tmp == 0) {
            buffer[--pos] = '0';
        } else {
            while (tmp > 0) {
                int d = tmp % t;
                buffer[--pos] = (d < 10) ? ('0' + d) : ('a' + (d - 10));
                tmp /= t;
            }
        }
        puts(buffer + pos);
    }
}

int main(void) {
    char *line = NULL;
    size_t len = 0;
    ssize_t nread;
    while ((nread = getline(&line, &len, stdin)) != -1) {
        if (nread > 0 && line[nread - 1] == '\n') {
            line[nread - 1] = '\0';
        }
        process_line(line);
    }
    free(line);
    return 0;
}
