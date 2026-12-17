#include <iostream>
#include <vector>
#include <algorithm>
#include <cstdint>

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);

    int n;
    if (!(std::cin >> n)) {
        return 0;
    }

    if (n == 0) {
        return 0;
    }

    struct Interval {
        int32_t start;
        int32_t end;
    };

    std::vector<Interval> intervals;
    intervals.reserve(n);

    for (int i = 0; i < n; ++i) {
        int32_t a, b;
        std::cin >> a >> b;
        intervals.push_back({a, b});
    }

    // Sort by start, then by end
    std::sort(intervals.begin(), intervals.end(), [](const Interval& x, const Interval& y) {
        if (x.start != y.start) return x.start < y.start;
        return x.end < y.end;
    });

    // Merge intervals
    std::vector<Interval> merged;
    merged.reserve(n);

    Interval current = intervals[0];
    for (size_t i = 1; i < intervals.size(); ++i) {
        const Interval& next = intervals[i];
        // Check if overlapping or adjacent: next.start <= current.end + 1
        // Need to be careful with overflow: current.end is int32_t, adding 1 could overflow.
        // Since values fit in 32-bit signed integers, we need to handle the case where current.end == INT32_MAX.
        // If current.end == INT32_MAX, then no integer can be adjacent after it (since max+1 overflows).
        // So adjacency check: next.start <= current.end + 1 only valid if current.end < INT32_MAX.
        
        bool should_merge = false;
        if (current.end == INT32_MAX) {
            // Can't have anything beyond INT32_MAX, so only merge if next.start <= current.end (which is always true since next.start >= current.start and sorted, but actually next.start could be > current.end? No, if current.end is MAX, any next.start <= MAX. But they overlap if next.start <= current.end which is always true.)
            // Actually if current.end == INT32_MAX, then any interval starting at or before INT32_MAX overlaps. Since all starts are <= INT32_MAX, they all overlap.
            should_merge = true;
        } else {
            // current.end + 1 won't overflow
            int64_t threshold = static_cast<int64_t>(current.end) + 1;
            should_merge = (static_cast<int64_t>(next.start) <= threshold);
        }

        if (should_merge) {
            if (next.end > current.end) {
                current.end = next.end;
            }
        } else {
            merged.push_back(current);
            current = next;
        }
    }
    merged.push_back(current);

    // Output
    for (const auto& iv : merged) {
        std::cout << iv.start << " " << iv.end << "\n";
    }

    return 0;
}
