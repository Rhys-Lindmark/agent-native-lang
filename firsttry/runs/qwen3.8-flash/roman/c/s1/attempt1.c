#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>

static const int values[] = {1000, 900, 500, 400, 100, 90, 50, 40, 10, 9, 5, 4, 1};
static const char *symbols[] = {"M", "CM", "D", "CD", "C", "XC", "L", "XL", "X", "IX", "V", "IV", "I"};

static void to_roman(int n, char *buf) {
    buf[0] = '\0';
    for (int i = 0; i < 13; i++) {
        while (n >= values[i]) {
            strcat(buf, symbols[i]);
            n -= values[i];
        }
    }
}

static int from_roman(const char *s) {
    if (!s || !*s) return -1;
    
    // First, parse the string into individual tokens and check basic validity
    int total = 0;
    const char *p = s;
    
    while (*p) {
        int val = 0;
        int len = 0;
        
        // Try to match longest possible symbol first
        if (strncmp(p, "CM", 2) == 0) { val = 900; len = 2; }
        else if (strncmp(p, "CD", 2) == 0) { val = 400; len = 2; }
        else if (strncmp(p, "XC", 2) == 0) { val = 90; len = 2; }
        else if (strncmp(p, "XL", 2) == 0) { val = 40; len = 2; }
        else if (strncmp(p, "IX", 2) == 0) { val = 9; len = 2; }
        else if (strncmp(p, "IV", 2) == 0) { val = 4; len = 2; }
        else if (*p == 'M') { val = 1000; len = 1; }
        else if (*p == 'D') { val = 500; len = 1; }
        else if (*p == 'C') { val = 100; len = 1; }
        else if (*p == 'L') { val = 50; len = 1; }
        else if (*p == 'X') { val = 10; len = 1; }
        else if (*p == 'V') { val = 5; len = 1; }
        else if (*p == 'I') { val = 1; len = 1; }
        else {
            return -1; // Invalid character
        }
        
        total += val;
        p += len;
    }
    
    // Check range
    if (total < 1 || total > 3999) return -1;
    
    // Verify canonical form by converting back
    char buf[64];
    to_roman(total, buf);
    if (strcmp(s, buf) != 0) return -1;
    
    return total;
}

int main(void) {
    char line[1024];
    
    while (fgets(line, sizeof(line), stdin)) {
        // Remove trailing newline
        size_t len = strlen(line);
        if (len > 0 && line[len-1] == '\n') {
            line[len-1] = '\0';
            len--;
        }
        
        // Skip blank lines
        if (len == 0) continue;
        
        // Parse command
        char cmd[64];
        char arg1[64];
        char arg2[64];
        
        int parsed = sscanf(line, "%63s %63s %63s", cmd, arg1, arg2);
        
        if (parsed < 2) {
            printf("ERR\n");
            continue;
        }
        
        if (strcmp(cmd, "toroman") == 0) {
            if (parsed != 2) {
                printf("ERR\n");
                continue;
            }
            // Validate N: decimal integer, no sign, no leading zero
            const char *n_str = arg1;
            if (*n_str == '\0') {
                printf("ERR\n");
                continue;
            }
            for (const char *p = n_str; *p; p++) {
                if (!isdigit((unsigned char)*p)) {
                    printf("ERR\n");
                    goto next_line;
                }
            }
            // Check for leading zero (but "0" itself would be invalid since range is 1-3999)
            if (n_str[0] == '0' && n_str[1] != '\0') {
                printf("ERR\n");
                goto next_line;
            }
            
            long n = strtol(n_str, NULL, 10);
            if (n < 1 || n > 3999) {
                printf("ERR\n");
                goto next_line;
            }
            
            char buf[64];
            to_roman((int)n, buf);
            printf("%s\n", buf);
        }
        else if (strcmp(cmd, "fromroman") == 0) {
            if (parsed != 2) {
                printf("ERR\n");
                continue;
            }
            int val = from_roman(arg1);
            if (val < 0) {
                printf("ERR\n");
            } else {
                printf("%d\n", val);
            }
        }
        else if (strcmp(cmd, "add") == 0) {
            if (parsed != 3) {
                printf("ERR\n");
                continue;
            }
            int v1 = from_roman(arg1);
            int v2 = from_roman(arg2);
            if (v1 < 0 || v2 < 0) {
                printf("ERR\n");
            } else {
                int sum = v1 + v2;
                if (sum < 1 || sum > 3999) {
                    printf("ERR\n");
                } else {
                    char buf[64];
                    to_roman(sum, buf);
                    printf("%s\n", buf);
                }
            }
        }
        else {
            printf("ERR\n");
        }
        
        next_line: ;
    }
    
    return 0;
}
