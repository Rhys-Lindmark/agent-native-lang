#include <stdio.h>
#include <string.h>
#include <stdlib.h>

/**
 * Since __int128 is a GNU extension and not part of the C standard,
 * we must implement a helper function to print it as a decimal string.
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
    int idx = 0;
    while (n > 0) {
        buf[idx++] = (char)((n % 10) + '0');
        n /= 10;
    }
    for (int i = idx - 1; i >= 0; i--) {
        putchar(buf[i]);
    }
    putchar('\n');
}

/**
 * Helper to parse 64-bit integers from stdin.
 * __int128 is used for accumulation to prevent overflow.
 */
int main(void) {
    __int128 total_sum = 0;
    __int128 max_prefix_sum = 0;
    __int128 current_prefix_sum = 0;
    int has_input = 0;

    char line[128];
    while (fgets(line, sizeof(line), stdin)) {
        // Skip empty lines or lines containing only whitespace
        char *ptr = line;
        while (*ptr == ' ' || *ptr == '\t' || *ptr == '\r' || *ptr == '\n') {
            ptr++;
        }
        if (*ptr == '\0') continue;

        // Parse the integer from the line
        char *endptr;
        long long val = strtoll(ptr, &endptr, 10);
        
        // Basic validation: ensure we actually read a number
        if (ptr == endptr) continue;

        has_input = 1;
        current_prefix_sum += val;
        total_sum += val;

        if (current_prefix_sum > max_prefix_sum) {
            max_prefix_sum = current_prefix_sum;
        }
    }

    // If no input was provided, the problem specifies printing 0 and 0.
    // The initialized values of total_sum and max_prefix_sum already handle this.
    print_int128(total_sum);
    print_int128(max_prefix_sum);

    return 0;
}
