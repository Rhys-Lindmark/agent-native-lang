#include <stdio.h>
#include <string.h>
#include <stdlib.h>

typedef struct {
    int val;
    const char *sym;
} RomanMap;

static const RomanMap ROMAN_TABLE[] = {
    {1000, "M"}, {900, "CM"}, {500, "D"}, {400, "CD"},
    {100, "C"}, {90, "XC"}, {50, "L"}, {40, "XL"},
    {10, "X"}, {9, "IX"}, {5, "V"}, {4, "IV"}, {1, "I"}
};

int to_roman_val(int n, char *buf) {
    if (n < 1 || n > 3999) return 0;
    buf[0] = '\0';
    int pos = 0;
    for (int i = 0; i < 13; i++) {
        while (n >= ROMAN_TABLE[i].val) {
            n -= ROMAN_TABLE[i].val;
            const char *s = ROMAN_TABLE[i].sym;
            while (*s) buf[pos++] = *s++;
        }
    }
    buf[pos] = '\0';
    return 1;
}

int from_roman_val(const char *s, int *res) {
    if (!s || *s == '\0') return 0;
    int total = 0;
    int n = (int)strlen(s);
    
    for (int i = 0; i < n; i++) {
        int val = 0;
        switch (s[i]) {
            case 'I': val = 1; break;
            case 'V': val = 5; break;
            case 'X': val = 10; break;
            case 'L': val = 50; break;
            case 'C': val = 100; break;
            case 'D': val = 500; break;
            case 'M': val = 1000; break;
            default: return 0;
        }
        
        if (i + 1 < n) {
            int next_val = 0;
            switch (s[i+1]) {
                case 'I': next_val = 1; break;
                case 'V': next_val = 5; break;
                case 'X': next_val = 10; break;
                case 'L': next_val = 50; break;
                case 'C': next_val = 100; break;
                case 'D': next_val = 500; break;
                case 'M': next_val = 1000; break;
                default: return 0;
            }
            if (next_val > val) {
                // Valid subtractive pairs only
                if (!((val == 1 && (next_val == 5 || next_val == 10)) ||
                      (val == 10 && (next_val == 50 || next_val == 100)) ||
                      (val == 100 && (next_val == 500 || next_val == 1000)))) return 0;
                total += (next_val - val);
                i++;
                continue;
            }
        }
        total += val;
    }

    if (total < 1 || total > 3999) return 0;
    
    // Canonical check: regenerate and compare
    char check[20];
    if (!to_roman_val(total, check) || strcmp(check, s) != 0) return 0;
    
    *res = total;
    return 1;
}

int main(void) {
    char line[256];
    while (fgets(line, sizeof(line), stdin)) {
        // Remove trailing newline
        line[strcspn(line, "\r\n")] = 0;
        
        char *token = strtok(line, " ");
        if (!token) continue;

        if (strcmp(token, "toroman") == 0) {
            char *val_str = strtok(NULL, " ");
            if (val_str) {
                // No sign, no leading zero
                if (val_str[0] == '0' || val_str[0] == '-' || val_str[0] == '+') {
                    printf("ERR\n");
                } else {
                    char *endptr;
                    long n = strtol(val_str, &endptr, 10);
                    if (*endptr == '\0') {
                        char res[20];
                        if (to_roman_val((int)n, res)) printf("%s\n", res);
                        else printf("ERR\n");
                    } else printf("ERR\n");
                }
            } else printf("ERR\n");
        } else if (strcmp(token, "fromroman") == 0) {
            char *s = strtok(NULL, " ");
            if (s) {
                int val;
                if (from_roman_val(s, &val)) printf("%d\n", val);
                else printf("ERR\n");
            } else printf("ERR\n");
        } else if (strcmp(token, "add") == 0) {
            char *s1 = strtok(NULL, " ");
            char *s2 = strtok(NULL, " ");
            if (s1 && s2) {
                int v1, v2;
                if (from_roman_val(s1, &v1) && from_roman_val(s2, &v2)) {
                    int sum = v1 + v2;
                    char res[20];
                    if (to_roman_val(sum, res)) printf("%s\n", res);
                    else printf("ERR\n");
                } else printf("ERR\n");
            } else printf("ERR\n");
        } else {
            printf("ERR\n");
        }
    }
    return 0;
}
