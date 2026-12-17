#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include <ctype.h>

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
    int n = strlen(s);
    if (n == 0) return 0;
    int total = 0;
    int last_val = 0;
    
    // Validation for canonical form: 
    // 1. Only valid chars. 2. No more than 3 consecutive I, X, C, M.
    // 3. V, L, D cannot repeat. 4. Subtractive pairs are specific.
    int count_same = 0;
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
        
        if (val > last_val) {
            if (last_val != 0) {
                // Only I can precede V/X, X precede L/C, C precede D/M
                if (!((last_val == 1 && (val == 5 || val == 10)) ||
                      (last_val == 10 && (val == 50 || val == 100)) ||
                      (last_val == 100 && (val == 500 || val == 1000)))) return 0;
                total -= last_val;
            }
            count_same = 1;
        } else {
            count_same = (val == last_val) ? count_same + 1 : 1;
            if (count_same > 3) return 0;
            if (val == 5 || val == 50 || val == 500) {
                if (count_same > 1) return 0;
            }
        }
        total += val;
        last_val = val;
    }

    // Final check: regenerate the numeral to ensure it was canonical
    char check[20];
    if (!to_roman_val(total, check) || strcmp(check, s) != 0) return 0;
    
    *res = total;
    return 1;
}

int main(void) {
    char line[256];
    while (fgets(line, sizeof(line), stdin)) {
        if (line[0] == '\n' || line[0] == '\r' || line[0] == '\0') continue;
        
        char cmd[32];
        if (sscanf(line, "%31s", cmd) != 1) continue;

        if (strcmp(cmd, "toroman") == 0) {
            int n;
            char num_str[32];
            if (sscanf(line + strlen(cmd) + 1, "%31s", num_str) == 1) {
                // Check for leading zeros or signs
                if (num_str[0] == '0' || num_str[0] == '-' || num_str[0] == '+') {
                    printf("ERR\n");
                } else {
                    if (sscanf(num_str, "%d", &n) == 1) {
                        char res[20];
                        if (to_roman_val(n, res)) printf("%s\n", res);
                        else printf("ERR\n");
                    } else printf("ERR\n");
                }
            } else printf("ERR\n");
        } else if (strcmp(cmd, "fromroman") == 0) {
            char s[32];
            if (sscanf(line + strlen(cmd) + 1, "%31s", s) == 1) {
                int val;
                if (from_roman_val(s, &val)) printf("%d\n", val);
                else printf("ERR\n");
            } else printf("ERR\n");
        } else if (strcmp(cmd, "add") == 0) {
            char s1[32], s2[32];
            if (sscanf(line + strlen(cmd) + 1, "%31s %31s", s1, s2) == 2) {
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
