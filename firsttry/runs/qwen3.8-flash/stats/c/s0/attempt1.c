#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>
#include <math.h>

static long long gcd_ll(long long a, long long b) {
    if (a < 0) a = -a;
    if (b < 0) b = -b;
    while (b != 0) {
        long long t = b;
        b = a % b;
        a = t;
    }
    return a;
}

int main(void) {
    char *line = NULL;
    size_t cap = 0;
    ssize_t len;
    int line_num = 0;
    
    /* Store integers in an array */
    long long *arr = NULL;
    int arr_size = 0;
    int arr_cap = 0;
    
    int error_occurred = 0;
    int error_line = 0;
    
    while ((len = getline(&line, &cap, stdin)) != -1) {
        line_num++;
        
        /* Remove trailing newline if present */
        if (len > 0 && line[len-1] == '\n') {
            line[len-1] = '\0';
            len--;
        }
        /* Handle possible \r\n just in case, though spec says optional - and digits */
        if (len > 0 && line[len-1] == '\r') {
            line[len-1] = '\0';
            len--;
        }
        
        /* Check for empty line: skip it */
        if (len == 0) {
            continue;
        }
        
        /* Validate the line: optional '-' followed by one or more decimal digits */
        int pos = 0;
        if (line[pos] == '-') {
            pos++;
        }
        
        /* Must have at least one digit after optional minus */
        if (pos >= len) {
            error_occurred = 1;
            error_line = line_num;
            break;
        }
        
        int has_digit = 0;
        for (; pos < len; pos++) {
            if (!isdigit((unsigned char)line[pos])) {
                error_occurred = 1;
                error_line = line_num;
                break;
            }
            has_digit = 1;
        }
        
        if (error_occurred) break;
        
        if (!has_digit) {
            error_occurred = 1;
            error_line = line_num;
            break;
        }
        
        /* Parse the integer value */
        /* Use strtoll to handle conversion, but we already validated format */
        char *endptr;
        errno = 0;
        long long val = strtoll(line, &endptr, 10);
        
        /* Check range: -1000000000 <= v <= 1000000000 */
        if (val < -1000000000LL || val > 1000000000LL) {
            error_occurred = 1;
            error_line = line_num;
            break;
        }
        
        /* Add to array */
        if (arr_size >= arr_cap) {
            arr_cap = arr_cap == 0 ? 16 : arr_cap * 2;
            arr = realloc(arr, arr_cap * sizeof(long long));
            if (!arr) {
                fprintf(stderr, "Memory allocation failed\n");
                exit(1);
            }
        }
        arr[arr_size++] = val;
    }
    
    free(line);
    
    if (error_occurred) {
        printf("ERR %d\n", error_line);
        return 0;
    }
    
    if (arr_size == 0) {
        printf("EMPTY\n");
        return 0;
    }
    
    /* Compute sum, min, max */
    long long sum = 0;
    long long min_val = arr[0];
    long long max_val = arr[0];
    
    for (int i = 0; i < arr_size; i++) {
        sum += arr[i];
        if (arr[i] < min_val) min_val = arr[i];
        if (arr[i] > max_val) max_val = arr[i];
    }
    
    /* Sort for median */
    /* Using qsort with comparison function */
    static int cmp(const void *a, const void *b) {
        long long la = *(const long long *)a;
        long long lb = *(const long long *)b;
        if (la < lb) return -1;
        if (la > lb) return 1;
        return 0;
    }
    
    qsort(arr, arr_size, sizeof(long long), cmp);
    
    /* Lower median: index (count - 1) / 2 */
    int median_idx = (arr_size - 1) / 2;
    long long median = arr[median_idx];
    
    /* Mean as reduced fraction */
    long long p = sum;
    long long q = arr_size;
    
    /* Reduce fraction */
    long long g = gcd_ll(p, q);
    if (g != 0) {
        p /= g;
        q /= g;
    }
    
    /* Ensure sign is on numerator, denominator positive */
    if (q < 0) {
        q = -q;
        p = -p;
    }
    
    printf("sum %lld\n", sum);
    printf("min %lld max %lld\n", min_val, max_val);
    printf("median %lld\n", median);
    printf("mean %lld/%lld\n", p, q);
    
    free(arr);
    
    return 0;
}
