#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>
#include <stdint.h>

typedef unsigned __int128 uint128;

int get_digit(char c) {
    if (c >= '0' && c <= '9') return c - '0';
    if (c >= 'a' && c <= 'z') return c - 'a' + 10;
    if (c >= 'A' && c <= 'Z') return c - 'A' + 10;
    return -1;
}

int is_valid_base_str(const char *s) {
    if (*s == '\0') return 0;
    if (*s == '0') return 0; // No leading zeros
    if (*s < '0' || *s > '9') return 0; // No signs or non-digits
    for (int i = 0; s[i]; i++) {
        if (s[i] < '0' || s[i] > '9') return 0;
    }
    return 1;
}

void process_line(char *line) {
    char *tokens[3];
    int count = 0;
    char *ptr = line;
    
    while (*ptr && count < 3) {
        while (*ptr && *ptr == ' ') ptr++;
        if (*ptr == '\0') break;
        tokens[count++] = ptr;
        while (*ptr && *ptr != ' ') ptr++;
        if (*ptr != '\0') *ptr++ = '\0';
    }
    
    // Check if there are trailing tokens
    while (*ptr) {
        if (*ptr != ' ') {
            count = 4; // Mark as invalid
            break;
        }
        ptr++;
    }

    if (count != 3) {
        printf("ERR\n");
        return;
    }

    if (!is_valid_base_str(tokens[0]) || !is_valid_base_str(tokens[1])) {
        printf("ERR\n");
        return;
    }

    int F = atoi(tokens[0]);
    int T = atoi(tokens[1]);
    if (F < 2 || F > 36 || T < 2 || T > 36) {
        printf("ERR\n");
        return;
    }

    char *D = tokens[2];
    if (*D == '\0') {
        printf("ERR\n");
        return;
    }

    uint128 val = 0;
    uint128 limit = (uint128)1 << 64;

    for (int i = 0; D[i]; i++) {
        int digit = get_digit(D[i]);
        if (digit == -1 || digit >= F) {
            printf("ERR\n");
            return;
        }
        val = val * F + digit;
    }

    if (val >= limit) {
        printf("OVERFLOW\n");
        return;
    }

    if (val == 0) {
        printf("0\n");
        return;
    }

    char buffer[128];
    int pos = 0;
    uint64_t v64 = (uint64_t)val;
    while (v64 > 0) {
        int rem = v64 % T;
        buffer[pos++] = (rem < 10) ? (rem + '0') : (rem - 10 + 'a');
        v64 /= T;
    }

    for (int i = pos - 1; i >= 0; i--) {
        putchar(buffer[i]);
    }
    putchar('\n');
}

int main() {
    char line[1024];
    while (fgets(line, sizeof(line), stdin)) {
        line[strcspn(line, "\r\n")] = 0;
        if (line[0] == '\0') continue;
        process_line(line);
    }
    return 0;
}

