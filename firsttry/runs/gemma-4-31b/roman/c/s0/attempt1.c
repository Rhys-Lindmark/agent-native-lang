#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>

typedef struct {
    int value;
    const char *symbol;
} RomanMap;

static const RomanMap ROMAN_TABLE[] = {
    {1000, "M"}, {900, "CM"}, {500, "D"}, {400, "CD"},
    {100, "C"}, {90, "XC"}, {50, "L"}, {40, "XL"},
    {10, "X"}, {9, "IX"}, {5, "V"}, {4, "IV"}, {1, "I"}
};

void toroman(int n, char *buf) {
    buf[0] = '\0';
    for (int i = 0; i < 13; i++) {
        while (n >= ROMAN_TABLE[i].value) {
            strcat(buf, ROMAN_TABLE[i].symbol);
            n -= ROMAN_TABLE[i].value;
        }
    }
}

int fromroman(const char *s) {
    int total = 0;
    int prev = 0;
    for (int i = (int)strlen(s) - 1; i >= 0; i--) {
        int curr = 0;
        switch (s[i]) {
            case 'I': curr = 1; break;
            case 'V': curr = 5; break;
            case 'X': curr = 10; break;
            case 'L': curr = 50; break;
            case 'C': curr = 100; break;
            case 'D': curr = 500; break;
            case 'M': curr = 1000; break;
            default: return -1;
        }
        if (curr >= prev) {
            total += curr;
        } else {
            total -= curr;
        }
        prev = curr;
    }
    return total;
}

int is_canonical(int n) {
    if (n < 1 || n > 3999) return 0;
    char buf[20];
    toroman(n, buf);
    return 1; // Valid range handled by caller or logic
}

int validate_canonical(const char *s) {
    int val = fromroman(s);
    if (val < 1 || val > 3999) return 0;
    char buf[20];
    toroman(val, buf);
    return strcmp(s, buf) == 0;
}

int main(void) {
    char line[256];
    while (fgets(line, sizeof(line), stdin)) {
        char *trimmed = line;
        while (*trimmed && isspace(*trimmed)) trimmed++;
        if (*trimmed == '\0') continue;

        char cmd[32], arg1[64], arg2[64];
        int args = sscanf(trimmed, "%s %s %s", cmd, arg1, arg2);

        if (strcmp(cmd, "toroman") == 0 && args == 2) {
            if (arg1[0] == '0' || (arg1[0] == '-' && arg1[1] != '\0')) {
                printf("ERR\n");
            } else {
                char *endptr;
                long n = strtol(arg1, &endptr, 10);
                if (*endptr != '\0' || n < 1 || n > 3999) {
                    printf("ERR\n");
                } else {
                    char buf[20];
                    toroman((int)n, buf);
                    printf("%s\n", buf);
                }
            }
        } else if (strcmp(cmd, "fromroman") == 0 && args == 2) {
            if (validate_canonical(arg1)) {
                printf("%d\n", fromroman(arg1));
            } else {
                printf("ERR\n");
            }
        } else if (strcmp(cmd, "add") == 0 && args == 3) {
            if (validate_canonical(arg1) && validate_canonical(arg2)) {
                int sum = fromroman(arg1) + fromroman(arg2);
                if (sum < 1 || sum > 3999) {
                    printf("ERR\n");
                } else {
                    char buf[20];
                    toroman(sum, buf);
                    printf("%s\n", buf);
                }
            } else {
                printf("ERR\n");
            }
        } else {
            printf("ERR\n");
        }
    }
    return 0;
}
