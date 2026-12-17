#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <limits.h>

#define MAX_LINES 100000
#define MAX_LINE_LEN 100000

static int cmp_int(const void *a, const void *b) {
    long long x = *(const long long *)a;
    long long y = *(const long long *)b;
    if (x < y) return -1;
    if (x > y) return 1;
    return 0;
}

static long long gcd_ll(long long a, long long b) {
    if (a < 0) a = -a;
    if (b < 0) b = -b;
    while (b) {
        long long t = a % b;
        a = b;
        b = t;
    }
    return a;
}

int main(void) {
    long long *vals = malloc(sizeof(long long) * MAX_LINES);
    if (!vals) return 0;

    char *line = malloc(MAX_LINE_LEN + 2);
    if (!line) { free(vals); return 0; }

    long long count = 0;
    long long line_no = 0;
    int err = 0;

    while (1) {
        if (!fgets(line, MAX_LINE_LEN + 2, stdin)) {
            break;
        }
        line_no++;
        size_t len = strlen(line);
        int had_newline = 0;
        if (len > 0 && line[len - 1] == '\n') {
            had_newline = 1;
            line[len - 1] = '\0';
            len--;
        }
        if (len > 0 && line[len - 1] == '\r') {
            line[len - 1] = '\0';
            len--;
        }

        if (len == 0) {
            continue;
        }

        int valid = 1;
        size_t i = 0;
        int neg = 0;
        if (line[0] == '-') {
            neg = 1;
            i = 1;
            if (len == 1) valid = 0;
        }
        if (valid) {
            for (size_t j = i; j < len; j++) {
                if (line[j] < '0' || line[j] > '9') {
                    valid = 0;
                    break;
                }
            }
        }
        long long v = 0;
        if (valid) {
            for (size_t j = i; j < len; j++) {
                v = v * 10 + (line[j] - '0');
                if (v > 1000000000LL) {
                    valid = 0;
                    break;
                }
            }
            if (valid && neg) v = -v;
            if (v < -1000000000LL || v > 1000000000LL) valid = 0;
        }

        if (!valid) {
            printf("ERR %lld\n", line_no);
            err = 1;
            break;
        }

        if (count < MAX_LINES) {
            vals[count++] = v;
        }

        if (!had_newline) {
            break;
        }
    }

    if (err) {
        free(line);
        free(vals);
        return 0;
    }

    if (count == 0) {
        printf("EMPTY\n");
        free(line);
        free(vals);
        return 0;
    }

    long long sum = 0;
    long long mn = vals[0], mx = vals[0];
    for (long long i = 0; i < count; i++) {
        sum += vals[i];
        if (vals[i] < mn) mn = vals[i];
        if (vals[i] > mx) mx = vals[i];
    }

    qsort(vals, count, sizeof(long long), cmp_int);
    long long median = vals[(count - 1) / 2];

    long long p = sum;
    long long q = count;
    long long g = gcd_ll(p, q);
    if (g != 0) {
        p /= g;
        q /= g;
    }
    if (q < 0) { q = -q; p = -p; }
    if (p == 0) q = 1;

    printf("sum %lld\n", sum);
    printf("min %lld max %lld\n", mn, mx);
    printf("median %lld\n", median);
    printf("mean %lld/%lld\n", p, q);

    free(line);
    free(vals);
    return 0;
}
