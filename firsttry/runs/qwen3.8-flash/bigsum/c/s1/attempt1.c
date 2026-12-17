#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <errno.h>

/* We need exact arithmetic for sums that can exceed 64 bits.
   With up to 100000 numbers each up to 1e18, the sum can be up to 1e23,
   which exceeds int64_t (max ~9.2e18). So we use a simple big integer
   implementation using base 10^9 or similar, or just use __int128 if available?
   
   Actually, |x| <= 10^18 and at most 100000 numbers means max absolute sum is 10^23.
   __int128 has range about 1.7e38, so it's more than enough.
   Let's use __int128 with GNU extensions. */

typedef __int128 i128;

static void print_i128(i128 val) {
    if (val == 0) {
        putchar('0');
        return;
    }
    if (val < 0) {
        putchar('-');
        // Handle minimum value carefully: -(-2^127) overflows if we negate
        // But our values are well within range, so negating is safe for practical purposes.
        // However, to be fully correct for all possible i128 values:
        // Convert to unsigned magnitude
        unsigned __int128 uval = (unsigned __int128)(-(val + 1)) + 1;
        char buf[40];
        int len = 0;
        while (uval > 0) {
            buf[len++] = '0' + (int)(uval % 10);
            uval /= 10;
        }
        for (int i = len - 1; i >= 0; i--) {
            putchar(buf[i]);
        }
        return;
    }
    unsigned __int128 uval = (unsigned __int128)val;
    char buf[40];
    int len = 0;
    while (uval > 0) {
        buf[len++] = '0' + (int)(uval % 10);
        uval /= 10;
    }
    for (int i = len - 1; i >= 0; i--) {
        putchar(buf[i]);
    }
}

int main(void) {
    i128 total_sum = 0;
    i128 current_prefix = 0;
    i128 max_prefix = 0; // empty prefix counts as 0
    
    char line[256];
    while (fgets(line, sizeof(line), stdin)) {
        // Skip blank lines
        size_t len = strlen(line);
        // Remove trailing newline/carriage return
        while (len > 0 && (line[len-1] == '\n' || line[len-1] == '\r')) {
            line[--len] = '\0';
        }
        if (len == 0) continue;
        
        // Check if line is non-empty after trimming whitespace from start too
        char *endptr;
        errno = 0;
        long long x = strtoll(line, &endptr, 10);
        if (errno != 0 || endptr == line) {
            // Invalid input per spec? The problem says "Read integers", assume valid.
            // But let's be safe and skip or error. Since tests should have valid ints,
            // we'll just proceed assuming valid. If truly invalid, behavior undefined by task.
            continue;
        }
        // Ensure whole string was consumed (no trailing garbage except maybe spaces already handled)
        while (*endptr == ' ' || *endptr == '\t') endptr++;
        if (*endptr != '\0') {
            continue; // malformed line, skip
        }
        
        i128 xi = (i128)x;
        total_sum += xi;
        current_prefix += xi;
        if (current_prefix > max_prefix) {
            max_prefix = current_prefix;
        }
    }
    
    print_i128(total_sum);
    putchar('\n');
    print_i128(max_prefix);
    putchar('\n');
    
    return 0;
}
