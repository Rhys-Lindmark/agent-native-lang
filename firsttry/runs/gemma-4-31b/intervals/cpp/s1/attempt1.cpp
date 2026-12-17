#include <iostream>
#include <vector>
#include <algorithm>

/**
 * Problem: Merge overlapping or adjacent integer intervals.
 * Two intervals [a, b] and [c, d] merge if they overlap or if there is no 
 * integer between them (i.e., they are adjacent like [1, 2] and [3, 4]).
 * This means they merge if max(a, c) <= min(b, d) + 1.
 */

struct Interval {
    int start;
    int end;

    // Sort primarily by start point to allow linear merging
    bool operator<(const Interval& other) const {
        if (start != other.start) {
            return start < other.start;
        }
        return end < other.end;
    }
};

int main() {
    // Optimize I/O performance
    std::ios_base::sync_with_stdio(false);
    std::cin.tie(NULL);

    int n;
    if (!(std::cin >> n)) {
        return 0;
    }

    if (n <= 0) {
        return 0;
    }

    std::vector<Interval> intervals(n);
    for (int i = 0; i < n; ++i) {
        if (!(std::cin >> intervals[i].start >> intervals[i].end)) {
            break;
        }
    }

    // Step 1: Sort intervals by start point
    std::sort(intervals.begin(), intervals.end());

    // Step 2: Merge intervals
    std::vector<Interval> merged;
    merged.reserve(n);

    Interval current = intervals[0];

    for (int i = 1; i < n; ++i) {
        // Because we sorted by start, intervals[i].start >= current.start.
        // They merge if the start of the next is <= current.end + 1.
        // Example: [1, 2] and [3, 4] -> 3 <= 2 + 1 is true.
        if (intervals[i].start <= current.end + 1) {
            // Merge by updating the end point to the maximum of the two
            if (intervals[i].end > current.end) {
                current.end = intervals[i].end;
            }
        } else {
            // No overlap or adjacency, push the completed interval and start a new one
            merged.push_back(current);
            current = intervals[i];
        }
    }
    // Push the final interval
    merged.push_back(current);

    // Step 3: Print the results
    for (const auto& interval : merged) {
        std::cout << interval.start << " " << interval.end << "\n";
    }

    return 0;
}

