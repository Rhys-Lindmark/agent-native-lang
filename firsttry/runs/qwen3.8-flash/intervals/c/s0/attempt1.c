#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <limits.h>

typedef struct {
    int32_t start;
    int32_t end;
} Interval;

static int compare_intervals(const void *a, const void *b) {
    const Interval *ia = (const Interval *)a;
    const Interval *ib = (const Interval *)b;
    if (ia->start < ib->start) return -1;
    if (ia->start > ib->start) return 1;
    if (ia->end < ib->end) return -1;
    if (ia->end > ib->end) return 1;
    return 0;
}

int main(void) {
    int n;
    if (scanf("%d", &n) != 1 || n < 0) {
        /* Invalid input or negative n: treat as empty */
        return 0;
    }
    
    if (n == 0) {
        return 0;
    }
    
    Interval *intervals = malloc((size_t)n * sizeof(Interval));
    if (!intervals) {
        fprintf(stderr, "ERR\n");
        return 0;
    }
    
    for (int i = 0; i < n; i++) {
        int a, b;
        if (scanf("%d %d", &a, &b) != 2) {
            free(intervals);
            fprintf(stderr, "ERR\n");
            return 0;
        }
        intervals[i].start = (int32_t)a;
        intervals[i].end = (int32_t)b;
    }
    
    qsort(intervals, (size_t)n, sizeof(Interval), compare_intervals);
    
    /* Merge intervals */
    int merged_count = 0;
    Interval current = intervals[0];
    
    for (int i = 1; i < n; i++) {
        /* Check if intervals overlap or are adjacent.
         * Adjacent means current.end + 1 >= intervals[i].start
         * Overlap means current.end >= intervals[i].start
         * Combined: current.end + 1 >= intervals[i].start
         * But we must be careful with overflow when adding 1 to INT32_MAX.
         * If current.end is INT32_MAX, then no interval can be adjacent/overlapping beyond it in a way that requires merging forward, 
         * but actually if current.end == INT32_MAX, any next start <= INT32_MAX will satisfy current.end >= next.start (overlap).
         * The condition for merging is: intervals[i].start <= current.end + 1
         * To avoid overflow: if current.end == INT32_MAX, then always merge if next.start <= INT32_MAX (which is always true since start is int32).
         * More precisely: merge if intervals[i].start <= current.end || intervals[i].start == current.end + 1
         * Equivalently: intervals[i].start - 1 <= current.end, but subtraction can underflow.
         * Safest: check if current.end == INT32_MAX -> always overlaps (since next.start <= INT32_MAX).
         * Otherwise, check if intervals[i].start <= current.end + 1.
         */
        int should_merge = 0;
        if (current.end == INT32_MAX) {
            should_merge = 1;
        } else {
            /* current.end + 1 cannot overflow since current.end < INT32_MAX */
            if (intervals[i].start <= current.end + 1) {
                should_merge = 1;
            }
        }
        
        if (should_merge) {
            if (intervals[i].end > current.end) {
                current.end = intervals[i].end;
            }
        } else {
            /* Output the current merged interval and start a new one */
            printf("%d %d\n", current.start, current.end);
            current = intervals[i];
        }
    }
    /* Output the last merged interval */
    printf("%d %d\n", current.start, current.end);
    
    free(intervals);
    return 0;
}
