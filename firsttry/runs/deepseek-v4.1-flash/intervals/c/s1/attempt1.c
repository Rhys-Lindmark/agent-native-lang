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
    long n;
    if (scanf("%ld", &n) != 1) {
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

    Interval *v = (Interval *)malloc((size_t)n * sizeof(Interval));
    if (!v) {
        printf("ERR\n");
        return 0;
    }

    for (long i = 0; i < n; i++) {
        long long a, b;
        if (scanf("%lld %lld", &a, &b) != 2) {
            free(v);
            printf("ERR\n");
            return 0;
        }
        if (a > b) {
            long long t = a;
            a = b;
            b = t;
        }
        v[i].a = a;
        v[i].b = b;
    }

    qsort(v, (size_t)n, sizeof(Interval), cmp);

    long long ca = v[0].a, cb = v[0].b;
    for (long i = 1; i < n; i++) {
        if (v[i].a <= cb + 1) {
            if (v[i].b > cb) cb = v[i].b;
        } else {
            printf("%lld %lld\n", ca, cb);
            ca = v[i].a;
            cb = v[i].b;
        }
    }
    printf("%lld %lld\n", ca, cb);

    free(v);
    return 0;
}
