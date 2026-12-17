#include <stdio.h>
#include <string.h>
#include <ctype.h>
#include <stdlib.h>

static const struct {
    int value;
    const char *numeral;
} roman_map[] = {
    {1000, "M"}, {900, "CM"}, {500, "D"}, {400, "CD"},
    {100, "C"}, {90, "XC"}, {50, "L"}, {40, "XL"},
    {10, "X"}, {9, "IX"}, {5, "V"}, {4, "IV"}, {1, "I"}
};

static int to_roman(int n) {
    if (n < 1 || n > 3999) return -1;

    char buf[20];
    int pos = 0;

    for (size_t i = 0; i < sizeof(roman_map)/sizeof(roman_map[0]); ++i) {
        while (n >= roman_map[i].value) {
            n -= roman_map[i].value;
            size_t len = strlen(roman_map[i].numeral);
            memcpy(buf + pos, roman_map[i].numeral, len);
            pos += len;
        }
    }
    buf[pos] = '\0';

    return (int)strlen(buf);
}

static int from_roman(const char *s) {
    int total = 0;
    int prev_value = 0;

    for (const char *p = s + strlen(s) - 1; p >= s; --p) {
        char c = *p;
        int value = 0;

        switch (toupper(c)) {
            case 'M': value = 1000; break;
            case 'D': value = 500; break;
            case 'C': value = 100; break;
            case 'L': value = 50; break;
            case 'X': value = 10; break;
            case 'V': value = 5; break;
            case 'I': value = 1; break;
            default: return -1;
        }

        if (value < prev_value) {
            total -= value;
        } else {
            total += value;
        }
        prev_value = value;
    }

    // Validate the numeral is in canonical form
    char canonical[20];
    int len = to_roman(total);
    if (len < 0) return -1;
    if (to_roman(total) != (int)strlen(s)) return -1;

    return total;
}

static int is_valid_roman(const char *s) {
    if (s == NULL || *s == '\0') return 0;

    for (const char *p = s; *p; ++p) {
        char c = toupper(*p);
        if (c != 'M' && c != 'D' && c != 'C' && c != 'L' &&
            c != 'X' && c != 'V' && c != 'I') {
            return 0;
        }
    }

    return from_roman(s) >= 1 && from_roman(s) <= 3999;
}

static int is_valid_integer(const char *s) {
    if (s == NULL || *s == '\0') return 0;

    for (const char *p = s; *p; ++p) {
        if (!isdigit(*p)) return 0;
    }

    int n = atoi(s);
    return n >= 1 && n <= 3999;
}

int main(void) {
    char line[256];
    while (fgets(line, sizeof(line), stdin)) {
        char cmd[20];
        char arg1[100], arg2[100];
        int n = 0;

        if (sscanf(line, "%19s %99s %99s", cmd, arg1, arg2) < 1) {
            printf("ERR\n");
            continue;
        }

        if (strcmp(cmd, "toroman") == 0) {
            if (sscanf(line, "%19s %99s", cmd, arg1) != 2 || !is_valid_integer(arg1)) {
                printf("ERR\n");
                continue;
            }
            n = atoi(arg1);
            char buf[20];
            int len = to_roman(n);
            if (len < 0) {
                printf("ERR\n");
                continue;
            }
            memcpy(buf, line + 9, (size_t)len);
            buf[len] = '\0';
            printf("%s\n", buf);
        }
        else if (strcmp(cmd, "fromroman") == 0) {
            if (sscanf(line, "%19s %99s", cmd, arg1) != 2 || !is_valid_roman(arg1)) {
                printf("ERR\n");
                continue;
            }
            int val = from_roman(arg1);
            if (val < 1 || val > 3999) {
                printf("ERR\n");
                continue;
            }
            printf("%d\n", val);
        }
        else if (strcmp(cmd, "add") == 0) {
            if (sscanf(line, "%19s %99s %99s", cmd, arg1, arg2) != 3 ||
                !is_valid_roman(arg1) || !is_valid_roman(arg2)) {
                printf("ERR\n");
                continue;
            }
            int val1 = from_roman(arg1);
            int val2 = from_roman(arg2);
            if (val1 < 0 || val2 < 0 || val1 + val2 < 1 || val1 + val2 > 3999) {
                printf("ERR\n");
                continue;
            }
            char buf[20];
            int len = to_roman(val1 + val2);
            if (len < 0) {
                printf("ERR\n");
                continue;
            }
            memcpy(buf, line + 4, (size_t)len);
            buf[len] = '\0';
            printf("%s\n", buf);
        }
        else {
            printf("ERR\n");
        }
    }

    return 0;
}
