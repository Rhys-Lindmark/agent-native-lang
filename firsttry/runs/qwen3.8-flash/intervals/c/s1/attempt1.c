#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <limits.h>

typedef struct {
    int a;
    int b;
} Interval;

static int cmp_interval(const void *p1, const void *p2) {
    const Interval *i1 = (const Interval *)p1;
    const Interval *i2 = (const Interval *)p2;
    if (i1->a != i2->a) {
        return (i1->a > i2->a) - (i1->a < i2->a);
    }
    return (i1->b > i2->b) - (i1->b < i2->b);
}

int main(void) {
    int n;
    if (scanf("%d", &n) != 1 || n < 0) {
        printf("ERR\n");
        return 0;
    }

    if (n == 0) {
        return 0;
    }

    Interval *intervals = malloc(n * sizeof(Interval));
    if (!intervals) {
        printf("ERR\n");
        return 0;
    }

    for (int i = 0; i < n; i++) {
        if (scanf("%d %d", &intervals[i].a, &intervals[i].b) != 2) {
            free(intervals);
            printf("ERR\n");
            return 0;
        }
        /* Ensure a <= b as per problem statement, but swap just in case */
        if (intervals[i].a > intervals[i].b) {
            int tmp = intervals[i].a;
            intervals[i].a = intervals[i].b;
            intervals[i].b = tmp;
        }
    }

    qsort(intervals, n, sizeof(Interval), cmp_interval);

    /* Merge and output */
    int cur_a = intervals[0].a;
    int cur_b = intervals[0].b;

    for (int i = 1; i < n; i++) {
        int next_a = intervals[i].a;
        int next_b = intervals[i].b;

        /* Check if overlapping or adjacent:
         * Adjacent means no integer lies between them.
         * [cur_a, cur_b] and [next_a, next_b] are adjacent if cur_b + 1 >= next_a
         * But we must be careful with overflow. Since values fit in 32-bit signed ints,
         * cur_b could be INT_MAX. If cur_b is INT_MAX, then cur_b + 1 overflows.
         * However, if cur_b is INT_MAX, it cannot merge with any next_a because
         * next_a <= INT_MAX, and adjacency requires cur_b + 1 >= next_a.
         * Actually, if cur_b == INT_MAX, the only way to merge is if next_a <= INT_MAX
         * and they overlap. Overlap condition: next_a <= cur_b. Since cur_b=INT_MAX,
         * any valid next_a will satisfy next_a <= INT_MAX. So overlap covers it.
         * Let's use safe comparison:
         * Merge if next_a <= cur_b + 1.
         * To avoid overflow: if cur_b == INT_MAX, then cur_b + 1 is undefined/overflow.
         * In that case, merge only if next_a <= cur_b (which is always true for valid input).
         * Alternatively: merge if next_a - 1 <= cur_b. But next_a could be INT_MIN.
         * Better approach: 
         * They do NOT merge if next_a > cur_b + 1.
         * Equivalently, they merge if next_a <= cur_b + 1.
         * Handle overflow: if cur_b == INT_MAX, then cur_b+1 overflows. But if cur_b==INT_MAX,
         * then any next_a <= INT_MAX satisfies next_a <= cur_b, so they overlap. Thus they merge.
         * So if cur_b == INT_MAX, always merge.
         * Otherwise, check if next_a <= cur_b + 1.
         */
        int should_merge;
        if (cur_b == INT_MAX) {
            should_merge = 1;
        } else {
            should_merge = (next_a <= cur_b + 1);
        }

        if (should_merge) {
            if (next_b > cur_b) {
                cur_b = next_b;
            }
        } else {
            printf("%d %d\n", cur_a, cur_b);
            cur_a = next_a;
            cur_b = next_b;
        }
    }
    printf("%d %d\n", cur_a, cur_b);

    free(intervals);
    return 0;
}
