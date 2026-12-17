#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include <ctype.h>
#include <stdbool.h>

typedef struct {
    int value;
    const char* numeral;
} RomanPair;

static const RomanPair pairs[] = {
    {1000, "M"}, {900, "CM"}, {500, "D"}, {400, "CD"},
    {100, "C"}, {90, "XC"}, {50, "L"}, {40, "XL"},
    {10, "X"}, {9, "IX"}, {5, "V"}, {4, "IV"}, {1, "I"}
};
static const size_t pairs_count = sizeof(pairs)/sizeof(pairs[0]);

bool is_valid_roman(const char* s) {
    if (s == NULL || *s == '\0') return false;

    size_t i = 0;
    int prev_value = 0;
    int repeat_count = 1;

    while (*s) {
        bool found = false;
        for (size_t j = 0; j < pairs_count; j++) {
            size_t len = strlen(pairs[j].numeral);
            if (strncmp(s, pairs[j].numeral, len) == 0) {
                if (pairs[j].value > prev_value) {
                    // Check subtractive combinations are valid
                    if (prev_value != pairs[j/2*2].value) return false;
                }

                if (len == 1 && pairs[j].numeral[0] == prev_value) {
                    repeat_count++;
                    if (repeat_count > 3) return false;
                } else {
                    repeat_count = 1;
                }

                prev_value = pairs[j].value;
                s += len;
                found = true;
                break;
            }
        }
        if (!found) return false;
    }
    return true;
}

int roman_to_int(const char* s) {
    int result = 0;
    int prev_value = 0;

    while (*s) {
        bool found = false;
        for (size_t i = 0; i < pairs_count; i++) {
            size_t len = strlen(pairs[i].numeral);
            if (strncmp(s, pairs[i].numeral, len) == 0) {
                if (pairs[i].value > prev_value) {
                    result += pairs[i].value - 2 * prev_value;
                } else {
                    result += pairs[i].value;
                }
                prev_value = pairs[i].value;
                s += len;
                found = true;
                break;
            }
        }
        if (!found) return -1;
    }
    return result;
}

void int_to_roman(int num, char* buffer, size_t size) {
    buffer[0] = '\0';
    for (size_t i = 0; i < pairs_count; i++) {
        while (num >= pairs[i].value) {
            strncat(buffer, pairs[i].numeral, size - strlen(buffer) - 1);
            num -= pairs[i].value;
        }
    }
}

void process_toroman(const char* token) {
    char* end;
    long num = strtol(token, &end, 10);
    if (*end != '\0' || num < 1 || num > 3999) {
        printf("ERR\n");
        return;
    }
    char roman[20];
    int_to_roman((int)num, roman, sizeof(roman));
    printf("%s\n", roman);
}

void process_fromroman(const char* token) {
    if (!is_valid_roman(token)) {
        printf("ERR\n");
        return;
    }
    int value = roman_to_int(token);
    if (value < 1 || value > 3999) {
        printf("ERR\n");
        return;
    }
    printf("%d\n", value);
}

void process_add(const char* s1, const char* s2) {
    if (!is_valid_roman(s1) || !is_valid_roman(s2)) {
        printf("ERR\n");
        return;
    }
    int val1 = roman_to_int(s1);
    int val2 = roman_to_int(s2);
    int sum = val1 + val2;
    if (sum < 1 || sum > 3999) {
        printf("ERR\n");
        return;
    }
    char roman[20];
    int_to_roman(sum, roman, sizeof(roman));
    printf("%s\n", roman);
}

int main() {
    char line[100];
    while (fgets(line, sizeof(line), stdin)) {
        // Remove newline
        line[strcspn(line, "\n")] = '\0';

        if (strlen(line) == 0) continue;

        char* tokens[3];
        int token_count = 0;
        char* token = strtok(line, " ");
        while (token != NULL && token_count < 3) {
            tokens[token_count++] = token;
            token = strtok(NULL, " ");
        }

        if (token_count == 0) continue;

        if (strcmp(tokens[0], "toroman") == 0 && token_count == 2) {
            process_toroman(tokens[1]);
        } else if (strcmp(tokens[0], "fromroman") == 0 && token_count == 2) {
            process_fromroman(tokens[1]);
        } else if (strcmp(tokens[0], "add") == 0 && token_count == 3) {
            process_add(tokens[1], tokens[2]);
        } else {
            printf("ERR\n");
        }
    }
    return 0;
}
