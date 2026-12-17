#include <stdio.h>
#include <stdlib.h>

typedef struct {
    long long a, b;
} Interval;

static int cmp(const void *x, const void *y) {
    const Interval *p = (const Interval *)x;
    const Interval *q = (const Interval *)y;
    if (p->a < q->a) return -1;
    if (p->a > q->a) return 1;
    if (p->b < q->b) return -1;
    if (p->b > q->b) return 1;
    return 0;
}

int main(void) {
    long long n;
    if (scanf("%lld", &n) != 1) {
        printf("ERR\n");
        return 0;
    }
    if (n < 0 || n > 100000) {
        printf("ERR\n");
        return 0;
    }
    if (n == 0) {
        return 0;
    }

    Interval *arr = malloc((size_t)n * sizeof(Interval));
    if (!arr) {
        printf("ERR\n");
        return 0;
    }

    for (long long i = 0; i < n; i++) {
        long long a, b;
        if (scanf("%lld %lld", &a, &b) != 2) {
            free(arr);
            printf("ERR\n");
            return 0;
        }
        if (a > b) {
            long long t = a; a = b; b = t;
        }
        arr[i].a = a;
        arr[i].b = b;
    }

    qsort(arr, (size_t)n, sizeof(Interval), cmp);

    long long ca = arr[0].a, cb = arr[0].b;
    for (long long i = 1; i < n; i++) {
        if (arr[i].a <= cb + 1) {
            if (arr[i].b > cb) cb = arr[i].b;
        } else {
            printf("%lld %lld\n", ca, cb);
            ca = arr[i].a;
            cb = arr[i].b;
        }
    }
    printf("%lld %lld\n", ca, cb);

    free(arr);
    return 0;
}
