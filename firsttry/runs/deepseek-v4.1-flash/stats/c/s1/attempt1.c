#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

static int cmp_ll(const void *a, const void *b) {
    long long x = *(const long long *)a;
    long long y = *(const long long *)b;
    return (x > y) - (x < y);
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
    char *line = NULL;
    size_t cap = 0;
    ssize_t len;

    long long *vals = NULL;
    size_t count = 0, vcap = 0;

    long long sum = 0;
    long long minv = 0, maxv = 0;
    int have_any = 0;

    long long lineno = 0;
    int error = 0;
    long long errline = 0;

    while ((len = getline(&line, &cap, stdin)) != -1) {
        lineno++;

        /* Strip trailing newline(s) - getline includes the '\n' */
        while (len > 0 && (line[len - 1] == '\n' || line[len - 1] == '\r')) {
            len--;
        }

        if (len == 0) {
            continue; /* empty line, skip */
        }

        if (error) continue;

        /* Validate: optional '-' then digits only */
        int valid = 1;
        ssize_t i = 0;
        int neg = 0;
        if (line[0] == '-') {
            neg = 1;
            i = 1;
            if (len == 1) valid = 0;
        }
        for (; i < len && valid; i++) {
            if (line[i] < '0' || line[i] > '9') valid = 0;
        }

        if (!valid) {
            error = 1;
            errline = lineno;
            continue;
        }

        /* Parse with range check */
        long long v = 0;
        int overflow = 0;
        for (i = neg ? 1 : 0; i < len; i++) {
            int d = line[i] - '0';
            if (v > (1000000000LL - d) / 10) {
                overflow = 1;
                break;
            }
            v = v * 10 + d;
        }
        if (neg) v = -v;

        if (overflow || v < -1000000000LL || v > 1000000000LL) {
            error = 1;
            errline = lineno;
            continue;
        }

        if (count == vcap) {
            vcap = vcap ? vcap * 2 : 16;
            vals = realloc(vals, vcap * sizeof(long long));
            if (!vals) { free(line); return 0; }
        }
        vals[count++] = v;
        sum += v;
        if (!have_any) {
            minv = maxv = v;
            have_any = 1;
        } else {
            if (v < minv) minv = v;
            if (v > maxv) maxv = v;
        }
    }

    free(line);

    if (error) {
        printf("ERR %lld\n", errline);
        free(vals);
        return 0;
    }

    if (count == 0) {
        printf("EMPTY\n");
        free(vals);
        return 0;
    }

    qsort(vals, count, sizeof(long long), cmp_ll);
    long long median = vals[(count - 1) / 2];

    /* Mean = sum / count, reduce */
    long long num = sum;
    long long den = (long long)count;
    long long g = gcd_ll(num, den);
    if (g == 0) g = 1;
    num /= g;
    den /= g;
    if (den < 0) { num = -num; den = -den; }

    printf("sum %lld\n", sum);
    printf("min %lld max %lld\n", minv, maxv);
    printf("median %lld\n", median);
    printf("mean %lld/%lld\n", num, den);

    free(vals);
    return 0;
}
