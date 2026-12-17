#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>
#include <stdint.h>
#include <stdbool.h>

typedef unsigned __int128 uint128;

static int get_digit_value(char c) {
    if (c >= '0' && c <= '9') return c - '0';
    if (c >= 'a' && c <= 'z') return c - 'a' + 10;
    if (c >= 'A' && c <= 'Z') return c - 'A' + 10;
    return -1;
}

static bool parse_base(const char *s, int *base) {
    if (s[0] == '0' || s[0] == '-' || s[0] == '+') return false;
    if (s[0] == '\0') return false;
    
    char *endptr;
    long val = strtol(s, &endptr, 10);
    if (*endptr != '\0') return false;
    if (val < 2 || val > 36) return false;
    
    *base = (int)val;
    return true;
}

void solve() {
    char line[1024];
    while (fgets(line, sizeof(line), stdin)) {
        line[strcspn(line, "\r\n")] = 0;
        if (line[0] == '\0') continue;

        char *tokens[3];
        int token_count = 0;
        char *ptr = line;
        
        while (*ptr && token_count < 3) {
            while (*ptr == ' ') ptr++;
            if (*ptr == '\0') break;
            tokens[token_count++] = ptr;
            while (*ptr && *ptr != ' ') ptr++;
            if (*ptr) *ptr++ = '\0';
        }
        
        // Check for trailing tokens
        while (*ptr) {
            if (*ptr != ' ') {
                token_count = 4; // Mark as invalid
                break;
            }
            ptr++;
        }

        if (token_count != 3) {
            printf("ERR\n");
            continue;
        }

        int F, T;
        if (!parse_base(tokens[0], &F) || !parse_base(tokens[1], &T)) {
            printf("ERR\n");
            continue;
        }

        uint128 value = 0;
        bool overflow = false;
        char *d_ptr = tokens[2];
        if (*d_ptr == '\0') {
            printf("ERR\n");
            continue;
        }

        bool invalid_digit = false;
        while (*d_ptr) {
            int digit = get_digit_value(*d_ptr);
            if (digit < 0 || digit >= F) {
                invalid_digit = true;
                break;
            }
            value = value * F + digit;
            if (value >= (uint128)1 << 64) {
                overflow = true;
            }
            d_ptr++;
        }

        if (invalid_digit) {
            printf("ERR\n");
        } else if (overflow) {
            printf("OVERFLOW\n");
        } else {
            if (value == 0) {
                printf("0\n");
            } else {
                char buf[128];
                int pos = 0;
                uint64_t v64 = (uint64_t)value;
                while (v64 > 0) {
                    int rem = v64 % T;
                    buf[pos++] = (rem < 10) ? (rem + '0') : (rem - 10 + 'a');
                    v64 /= T;
                }
                for (int i = pos - 1; i >= 0; i--) {
                    putchar(buf[i]);
                }
                putchar('\n');
            }
        }
    }
}

int main(void) {
    solve();
    return 0;
}
