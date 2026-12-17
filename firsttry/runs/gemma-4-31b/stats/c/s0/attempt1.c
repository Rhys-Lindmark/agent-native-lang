#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <errno.h>
#include <limits.h>

typedef long long ll;

ll gcd(ll a, ll b) {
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
    ll data[100000];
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

        // Validation: Only optional '-' and digits
        int start = 0;
        if (line[0] == '-') {
            start = 1;
            if (len == 1) { // just a "-"
                printf("ERR %d\n", line_num);
                return 0;
            }
        }

        for (int i = start; i < (int)len; i++) {
            if (line[i] < '0' || line[i] > '9') {
                printf("ERR %d\n", line_num);
                return 0;
            }
        }

        // Range check
        char *endptr;
        errno = 0;
        ll val = strtoll(line, &endptr, 10);
        if (errno == ERANGE || *endptr != '\0' || val < -1000000000LL || val > 1000000000LL) {
            printf("ERR %d\n", line_num);
            return 0;
        }
        data[count++] = val;
    }

    // Handle case where stdin ended without a final newline but had content
    // fgets handles this, but we need to ensure we didn't miss the last line
    // (The logic above handles it as long as the buffer isn't exceeded).

    if (count == 0) {
        // Check if we actually processed lines or if the file was empty
        // The prompt says "If there are no integers, print EMPTY"
        // This includes cases where only empty lines were provided.
        printf("EMPTY\n");
        return 0;
    }

    ll sum = 0;
    ll min_val = data[0];
    ll max_val = data[0];

    for (int i = 0; i < count; i++) {
        sum += data[i];
        if (data[i] < min_val) min_val = data[i];
        if (data[i] > max_val) max_val = data[i];
    }

    qsort(data, count, sizeof(ll), compare_ll);
    ll median = data[(count - 1) / 2];

    ll p = sum;
    ll q = (ll)count;
    ll common = gcd(p < 0 ? -p : p, q);
    p /= common;
    q /= common;

    printf("sum %lld\n", sum);
    printf("min %lld max %lld\n", min_val, max_val);
    printf("median %lld\n", median);
    printf("mean %lld/%lld\n", p, q);

    return 0;
}
