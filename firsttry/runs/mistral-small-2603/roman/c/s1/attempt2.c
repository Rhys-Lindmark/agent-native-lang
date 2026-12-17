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

static void int_to_roman(int n, char *buf) {
    if (n < 1 || n > 3999) {
        *buf = '\0';
        return;
    }

    buf[0] = '\0';
    for (size_t i = 0; i < sizeof(roman_map)/sizeof(roman_map[0]); ++i) {
        while (n >= roman_map[i].value) {
            strcat(buf, roman_map[i].numeral);
            n -= roman_map[i].value;
        }
    }
}

static int roman_to_int(const char *s) {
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

    return total;
}

static int is_valid_roman(const char *s) {
    if (s == NULL || *s == '\0') return 0;

    // Check for invalid characters
    for (const char *p = s; *p; ++p) {
        char c = toupper(*p);
        if (c != 'M' && c != 'D' && c != 'C' && c != 'L' &&
            c != 'X' && c != 'V' && c != 'I') {
            return 0;
        }
    }

    int value = roman_to_int(s);
    if (value < 1 || value > 3999) return 0;

    // Verify the numeral matches its decimal value
    char canonical[20];
    int_to_roman(value, canonical);
    return strcmp(s, canonical) == 0;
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
        // Remove trailing newline
        line[strcspn(line, "\n")] = '\0';

        char cmd[20];
        char arg1[100], arg2[100];
        int n = 0;

        if (sscanf(line, "%19s %99s %99s", cmd, arg1, arg2) < 1) {
            printf("ERR\n");
            continue;
        }

        if (strcmp(cmd, "toroman") == 0) {
            if (!is_valid_integer(arg1)) {
                printf("ERR\n");
                continue;
            }
            n = atoi(arg1);
            char roman[20];
            int_to_roman(n, roman);
            printf("%s\n", roman);
        }
        else if (strcmp(cmd, "fromroman") == 0) {
            if (!is_valid_roman(arg1)) {
                printf("ERR\n");
                continue;
            }
            int val = roman_to_int(arg1);
            printf("%d\n", val);
        }
        else if (strcmp(cmd, "add") == 0) {
            if (!is_valid_roman(arg1) || !is_valid_roman(arg2)) {
                printf("ERR\n");
                continue;
            }
            int val1 = roman_to_int(arg1);
            int val2 = roman_to_int(arg2);
            int sum = val1 + val2;
            if (sum < 1 || sum > 3999) {
                printf("ERR\n");
                continue;
            }
            char roman[20];
            int_to_roman(sum, roman);
            printf("%s\n", roman);
        }
        else {
            printf("ERR\n");
        }
    }

    return 0;
}
