#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>

int main(void) {
    static int values[100000];
    int count = 0;
    char line[128];
    int line_num = 0;

    while (fgets(line, sizeof(line), stdin)) {
        line_num++;
        
        // Remove trailing newline if present
        size_t len = strlen(line);
        if (len > 0 && line[len - 1] == '\n') {
            line[len - 1] = '\0';
            len--;
        }
        
        // Check for empty line
        if (len == 0) {
            continue;
        }
        
        // Validate format: optional '-' followed by one or more digits
        const char *p = line;
        if (*p == '-') {
            p++;
        }
        
        // Must have at least one digit after optional minus
        if (*p == '\0') {
            printf("ERR %d\n", line_num);
            return 0;
        }
        
        // All remaining characters must be digits
        while (*p != '\0') {
            if (!isdigit((unsigned char)*p)) {
                printf("ERR %d\n", line_num);
                return 0;
            }
            p++;
        }
        
        // Parse the integer
        long val = strtol(line, NULL, 10);
        
        // Check range
        if (val < -1000000000L || val > 1000000000L) {
            printf("ERR %d\n", line_num);
            return 0;
        }
        
        // Check that we haven't exceeded max lines (though problem says at most 100000)
        if (count >= 100000) {
            // According to spec, at most 100000 lines, so this shouldn't happen
            // but let's handle it gracefully
            printf("ERR %d\n", line_num);
            return 0;
        }
        
        values[count++] = (int)val;
    }
    
    // If no integers were read
    if (count == 0) {
        printf("EMPTY\n");
        return 0;
    }
    
    // Compute sum
    long long sum = 0;
    for (int i = 0; i < count; i++) {
        sum += values[i];
    }
    
    // Find min and max
    int min_val = values[0];
    int max_val = values[0];
    for (int i = 1; i < count; i++) {
        if (values[i] < min_val) min_val = values[i];
        if (values[i] > max_val) max_val = values[i];
    }
    
    // Sort for median
    // Use qsort
    qsort(values, count, sizeof(int), (__compar_fn_t)([](const void *a, const void *b) -> int {
        int ia = *(const int *)a;
        int ib = *(const int *)b;
        if (ia < ib) return -1;
        if (ia > ib) return 1;
        return 0;
    }));
    
    // Lower median: index (count - 1) / 2
    int median_idx = (count - 1) / 2;
    int median_val = values[median_idx];
    
    // Mean as reduced fraction
    // sum / count, reduce by gcd
    long long numerator = sum;
    long long denominator = count;
    
    // Handle sign: numerator carries the sign, denominator is positive
    if (denominator < 0) {
        denominator = -denominator;
        numerator = -numerator;
    }
    
    // Compute GCD of |numerator| and denominator
    long long a = numerator < 0 ? -numerator : numerator;
    long long b = denominator;
    
    // Euclidean algorithm
    while (b != 0) {
        long long t = b;
        b = a % b;
        a = t;
    }
    long long g = a;
    
    if (g > 0) {
        numerator /= g;
        denominator /= g;
    }
    
    // Output results
    printf("sum %lld\n", sum);
    printf("min %d max %d\n", min_val, max_val);
    printf("median %d\n", median_val);
    printf("mean %lld/%lld\n", numerator, denominator);
    
    return 0;
}
