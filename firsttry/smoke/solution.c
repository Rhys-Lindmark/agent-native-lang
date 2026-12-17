#include <stdio.h>

int main(void) {
    long long s = 0, v;
    while (scanf("%lld", &v) == 1) s += v;
    printf("%lld\n", s);
    return 0;
}
