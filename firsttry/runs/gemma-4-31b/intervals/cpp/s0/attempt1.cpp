#include <iostream>
#include <vector>
#include <algorithm>

/**
 * Problem: Merge overlapping or adjacent integer intervals.
 * An interval [a, b] and [c, d] are merged if they overlap or are adjacent.
 * Adjacent means there is no integer between them. 
 * If sorted by start point, [a, b] and [c, d] merge if c <= b + 1.
 */

struct Interval {
    int start;
    int end;

    // Sort primarily by start point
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
            // In case of unexpected EOF or malformed input
            intervals.resize(i);
            n = i;
            break;
        }
    }

    // Sort intervals by start point to process them linearly
    std::sort(intervals.begin(), intervals.end());

    std::vector<Interval> merged;
    merged.reserve(n);

    for (const auto& current : intervals) {
        if (merged.empty()) {
            merged.push_back(current);
        } else {
            Interval& last = merged.back();
            // Check for overlap or adjacency:
            // If the start of the current interval is <= the end of the last interval + 1,
            // they merge into one continuous integer range.
            if (current.start <= last.end + 1) {
                // Update the end of the last interval to be the maximum of the two
                if (current.end > last.end) {
                    last.end = current.end;
                }
            } else {
                // No overlap or adjacency, start a new merged interval
                merged.push_back(current);
            }
        }
    }

    // Print the resulting merged intervals
    for (const auto& interval : merged) {
        std::cout << interval.start << " " << interval.end << "\n";
    }

    return 0;
}

