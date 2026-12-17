#include <stdio.h>
#include <stdlib.h>

/**
 * The problem asks to merge closed integer intervals.
 * Two intervals [a, b] and [c, d] merge if they overlap or are adjacent.
 * Adjacent means there is no integer between them, which occurs if
 * max(a, c) <= min(b, d) + 1.
 * Since we sort them by start point, if we have [a, b] and [c, d] with a <= c,
 * they merge if c <= b + 1.
 */

typedef struct {
    int a;
    int b;
} Interval;

int compare_intervals(const void *p1, const void *p2) {
    const Interval *i1 = (const Interval *)p1;
    const Interval *i2 = (const Interval *)p2;
    if (i1->a < i2->a) return -1;
    if (i1->a > i2->a) return 1;
    if (i1->b < i2->b) return -1;
    if (i1->b > i2->b) return 1;
    return 0;
}

int main(void) {
    int n;
    if (scanf("%d", &n) != 1) {
        return 0;
    }

    if (n <= 0) {
        return 0;
    }

    Interval *intervals = malloc(sizeof(Interval) * n);
    if (!intervals) {
        return 0; // Memory allocation failure
    }

    for (int i = 0; i < n; i++) {
        if (scanf("%d %d", &intervals[i].a, &intervals[i].b) != 2) {
            // This case handles unexpected end of input
            n = i; 
            break;
        }
    }

    // Sort intervals by start point (a)
    qsort(intervals, n, sizeof(Interval), compare_intervals);

    if (n > 0) {
        int current_a = intervals[0].a;
        int current_b = intervals[0].b;

        for (int i = 1; i < n; i++) {
            // If the next interval starts before or exactly at current_b + 1, merge
            // Use long long for the check to avoid overflow if current_b is INT_MAX
            if ((long long)intervals[i].a <= (long long)current_b + 1) {
                if (intervals[i].b > current_b) {
                    current_b = intervals[i].b;
                }
            } else {
                // No overlap or adjacency, print current and move to next
                printf("%d %d\n", current_a, current_b);
                current_a = intervals[i].a;
                current_b = intervals[i].b;
            }
        }
        // Print the final interval
        printf("%d %d\n", current_a, current_b);
    }

    free(intervals);
    return 0;
}

