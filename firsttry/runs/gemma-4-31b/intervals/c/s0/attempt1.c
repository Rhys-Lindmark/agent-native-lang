#include <stdio.h>
#include <stdlib.h>

/**
 * Task: Merge overlapping or adjacent integer intervals.
 * Intervals [a, b] and [c, d] merge if they overlap or are adjacent.
 * Adjacent means if b + 1 == c or d + 1 == a.
 */

typedef struct {
    int start;
    int end;
} Interval;

// Comparator for qsort: sort primarily by start point.
int compare_intervals(const void *a, const void *b) {
    const Interval *ia = (const Interval *)a;
    const Interval *ib = (const Interval *)b;
    if (ia->start < ib->start) return -1;
    if (ia->start > ib->start) return 1;
    // If starts are equal, sort by end point (though not strictly necessary for this logic)
    if (ia->end < ib->end) return -1;
    if (ia->end > ib->end) return 1;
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
        if (scanf("%d %d", &intervals[i].start, &intervals[i].end) != 2) {
            // In case of malformed input, we treat it as n=0 or stop reading
            free(intervals);
            return 0;
        }
    }

    // Sort intervals by start point
    qsort(intervals, n, sizeof(Interval), compare_intervals);

    // Merge logic
    int current_start = intervals[0].start;
    int current_end = intervals[0].end;

    for (int i = 1; i < n; i++) {
        // Two intervals [s1, e1] and [s2, e2] merge if s2 <= e1 + 1
        // Since the list is sorted by start, s2 is always >= s1.
        if (intervals[i].start <= current_end + 1) {
            // Overlap or adjacent: extend the end if the new interval ends further
            if (intervals[i].end > current_end) {
                current_end = intervals[i].end;
            }
        } else {
            // No overlap/adjacency: print the finished interval and start a new one
            printf("%d %d\n", current_start, current_end);
            current_start = intervals[i].start;
            current_end = intervals[i].end;
        }
    }

    // Print the last interval
    printf("%d %d\n", current_start, current_end);

    free(intervals);
    return 0;
}

