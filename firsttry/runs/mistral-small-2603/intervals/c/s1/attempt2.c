#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <inttypes.h>

static int compare_intervals(const void *a, const void *b) {
    const int32_t *ia = (const int32_t *)a;
    const int32_t *ib = (const int32_t *)b;
    if (ia[0] != ib[0]) {
        return (ia[0] < ib[0]) ? -1 : 1;
    }
    return (ia[1] < ib[1]) ? -1 : 1;
}

int main(void) {
    int n;
    if (scanf("%d", &n) != 1) {
        return 0;
    }
    if (n == 0) {
        return 0;
    }
    if (n < 0 || n > 100000) {
        return 0;
    }

    int32_t (*intervals)[2] = malloc((size_t)n * sizeof(int32_t[2]));
    if (!intervals) {
        return 0;
    }

    for (int i = 0; i < n; ++i) {
        if (scanf("%" SCNd32 " %" SCNd32, &intervals[i][0], &intervals[i][1]) != 2) {
            free(intervals);
            return 0;
        }
        if (intervals[i][0] > intervals[i][1]) {
            free(intervals);
            return 0;
        }
    }

    qsort(intervals, (size_t)n, sizeof(int32_t[2]), compare_intervals);

    int32_t current_start = intervals[0][0];
    int32_t current_end = intervals[0][1];

    for (int i = 1; i < n; ++i) {
        if (intervals[i][0] <= current_end + 1) {
            if (intervals[i][1] > current_end) {
                current_end = intervals[i][1];
            }
        } else {
            printf("%" PRId32 " %" PRId32 "\n", current_start, current_end);
            current_start = intervals[i][0];
            current_end = intervals[i][1];
        }
    }
    printf("%" PRId32 " %" PRId32 "\n", current_start, current_end);

    free(intervals);
    return 0;
}
