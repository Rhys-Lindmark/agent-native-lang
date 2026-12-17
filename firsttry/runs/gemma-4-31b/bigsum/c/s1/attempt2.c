#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

/**
 * The task requires exact sums of up to 100,000 integers, each up to 10^18.
 * The maximum possible sum is 10^5 * 10^18 = 10^23.
 * A 64-bit signed integer (long long) can hold up to ~9 * 10^18.
 * A 128-bit signed integer (__int128, a GNU extension) can hold up to 
 * ~1.7 * 10^38, which is more than enough for 10^23.
 */

void print_int128(__int128 n) {
    if (n == 0) {
        printf("0\n");
        return;
    }
    if (n < 0) {
        printf("-");
        n = -n;
    }
    char buf[64];
    int pos = 0;
    while (n > 0) {
        buf[pos++] = (char)((n % 10) + '0');
        n /= 10;
    }
    for (int i = pos - 1; i >= 0; i--) {
        putchar(buf[i]);
    }
    putchar('\n');
}

int main(void) {
    __int128 total_sum = 0;
    __int128 max_prefix = 0;
    char line[256];

    while (fgets(line, sizeof(line), stdin)) {
        char *ptr = line;
        // Skip leading whitespace
        while (*ptr && (*ptr == ' ' || *ptr == '\t' || *ptr == '\r' || *ptr == '\n')) {
            ptr++;
        }
        // Ignore blank lines
        if (*ptr == '\0' || *ptr == '\n' || *ptr == '\r') {
            continue;
        }
        
        char *endptr;
        // strtoll is standard C99/C11/C17 and handles 64-bit integers
        long long val = strtoll(ptr, &endptr, 10);
        
        total_sum += val;
        if (total_sum > max_prefix) {
            max_prefix = total_sum;
        }
    }

    print_int128(total_sum);
    print_int128(max_prefix);

    return 0;
}

