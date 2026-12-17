#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>
#include <stdint.h>
#include <errno.h>

#define MAX_DIGITS 21

int validate_base(const char *s) {
    if (*s == '\0') return -1;
    for (; *s; ++s) {
        if (!isdigit((unsigned char)*s)) return -1;
    }
    errno = 0;
    unsigned long base = strtoul(s, NULL, 10);
    if (errno) return -1;
    if (base < 2 || base > 36) return -1;
    return (int)base;
}

int char_to_digit(char c) {
    c = tolower((unsigned char)c);
    if (c >= '0' && c <= '9') return c - '0';
    if (c >= 'a' && c <= 'z') return 10 + (c - 'a');
    return -1;
}

int validate_digit(int base, char c) {
    int d = char_to_digit(c);
    return (d >= 0 && d < base) ? d : -1;
}

int convert_base_to_uint64(uint64_t *result, const char *digits, int base) {
    *result = 0;
    for (; *digits; ++digits) {
        int d = char_to_digit(*digits);
        if (d < 0 || d >= base) return -1;
        if (*result > (UINT64_MAX - d) / base) return -1; // overflow check
        *result = *result * base + d;
    }
    return 0;
}

void print_in_base(uint64_t value, int base) {
    if (value == 0) {
        putchar('0');
        return;
    }
    char buffer[MAX_DIGITS];
    int pos = sizeof(buffer) - 1;
    buffer[pos] = '\0';
    while (value) {
        int d = value % base;
        buffer[--pos] = (d < 10) ? ('0' + d) : ('a' + (d - 10));
        value /= base;
    }
    fputs(buffer + pos, stdout);
}

void process_line(const char *line) {
    char f_str[3], t_str[3], d_str[MAX_DIGITS + 1];
    int n = sscanf(line, "%2s %2s %21s", f_str, t_str, d_str);
    if (n != 3) {
        puts("ERR");
        return;
    }

    int f = validate_base(f_str);
    int t = validate_base(t_str);
    if (f == -1 || t == -1) {
        puts("ERR");
        return;
    }

    uint64_t value;
    if (convert_base_to_uint64(&value, d_str, f) != 0) {
        puts("ERR");
        return;
    }

    print_in_base(value, t);
    putchar('\n');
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
