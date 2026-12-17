#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct {
    int start;
    int end;
} Interval;

int compare_intervals(const void *a, const void *b) {
    const Interval *ia = (const Interval *)a;
    const Interval *ib = (const Interval *)b;
    return ia->start - ib->start;
}

int main(void) {
    int n;
    if (scanf("%d", &n) != 1) {
        return 0; // No input or invalid input
    }

    if (n <= 0) {
        return 0;
    }

    Interval *intervals = malloc(n * sizeof(Interval));
    if (!intervals) {
        return 0; // Memory allocation failed
    }

    for (int i = 0; i < n; i++) {
        if (scanf("%d %d", &intervals[i].start, &intervals[i].end) != 2) {
            free(intervals);
            return 0; // Invalid input format
        }
    }

    // Sort intervals by start
    qsort(intervals, n, sizeof(Interval), compare_intervals);

    // Merge intervals
    Interval *merged = malloc(n * sizeof(Interval));
    if (!merged) {
        free(intervals);
        return 0;
    }

    int m = 0;
    merged[m] = intervals[0];

    for (int i = 1; i < n; i++) {
        if (intervals[i].start <= merged[m].end + 1) {
            // Merge with current interval
            if (intervals[i].end > merged[m].end) {
                merged[m].end = intervals[i].end;
            }
        } else {
            // Start new interval
            m++;
            merged[m] = intervals[i];
        }
    }
    m++;

    // Print merged intervals
    for (int i = 0; i < m; i++) {
        printf("%d %d\n", merged[i].start, merged[i].end);
    }

    free(intervals);
    free(merged);
    return 0;
}
