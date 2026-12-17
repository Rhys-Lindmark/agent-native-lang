#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <errno.h>
#include <limits.h>

typedef long long ll;

ll gcd(ll a, ll b) {
    a = llabs(a);
    b = llabs(b);
    while (b) {
        a %= b;
        ll tmp = a;
        a = b;
        b = tmp;
    }
    return a;
}

int compare_ll(const void *a, const void *b) {
    ll arg1 = *(const ll *)a;
    ll arg2 = *(const ll *)b;
    if (arg1 < arg2) return -1;
    if (arg1 > arg2) return 1;
    return 0;
}

int main(void) {
    char line[1024];
    ll *vals = malloc(100000 * sizeof(ll));
    int count = 0;
    int line_num = 0;

    while (fgets(line, sizeof(line), stdin)) {
        line_num++;
        
        // Remove trailing newline
        size_t len = strlen(line);
        if (len > 0 && line[len - 1] == '\n') {
            line[--len] = '\0';
        }

        if (len == 0) continue;

        // Validate format: optional '-', then one or more digits
        int start = 0;
        if (line[0] == '-') {
            start = 1;
            if (len == 1) {
                printf("ERR %d\n", line_num);
                free(vals);
                return 0;
            }
        }

        for (int i = start; i < (int)len; i++) {
            if (line[i] < '0' || line[i] > '9') {
                printf("ERR %d\n", line_num);
                free(vals);
                return 0;
            }
        }

        // Parse value and check range
        char *endptr;
        errno = 0;
        ll v = strtoll(line, &endptr, 10);
        if (errno == ERANGE || v < -1000000000LL || v > 1000000000LL) {
            printf("ERR %d\n", line_num);
            free(vals);
            return 0;
        }

        vals[count++] = v;
    }

    // Handle cases where fgets might have stopped due to line length 
    // (though problem constraints suggest lines are short)
    // The problem states at most 100,000 lines.

    if (count == 0) {
        printf("EMPTY\n");
        free(vals);
        return 0;
    }

    qsort(vals, count, sizeof(ll), compare_ll);

    ll sum = 0;
    for (int i = 0; i < count; i++) {
        sum += vals[i];
    }

    ll min_v = vals[0];
    ll max_v = vals[count - 1];
    ll median = vals[(count - 1) / 2];

    ll p = sum;
    ll q = count;
    ll common = gcd(p, q);
    p /= common;
    q /= common;

    printf("sum %lld\n", sum);
    printf("min %lld max %lld\n", min_v, max_v);
    printf("median %lld\n", median);
    printf("mean %lld/%lld\n", p, q);

    free(vals);
    return 0;
}
