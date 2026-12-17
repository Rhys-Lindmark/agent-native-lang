#include <iostream>
#include <vector>
#include <algorithm>

int main() {
    std::ios_base::sync_with_stdio(false);
    std::cin.tie(nullptr);

    int n;
    if (!(std::cin >> n)) {
        return 0;
    }

    std::vector<std::pair<int, int>> intervals;
    intervals.reserve(n);

    for (int i = 0; i < n; ++i) {
        int a, b;
        std::cin >> a >> b;
        intervals.push_back({a, b});
    }

    // Sort by start, then by end
    std::sort(intervals.begin(), intervals.end());

    std::vector<std::pair<int, int>> merged;
    if (!intervals.empty()) {
        merged.push_back(intervals[0]);
        for (size_t i = 1; i < intervals.size(); ++i) {
            auto& last = merged.back();
            const auto& curr = intervals[i];
            
            // Check if they overlap or are adjacent
            // Adjacent means: last.second + 1 == curr.first
            // Overlap means: curr.first <= last.second
            // Combined: curr.first <= last.second + 1
            // But we must be careful with overflow. Since values fit in int32, 
            // and a <= b, the worst case is INT_MAX. Adding 1 to INT_MAX overflows.
            // So check: if curr.first <= last.second (overlap) OR curr.first == last.second + 1 (adjacent)
            // To avoid overflow on last.second + 1, we can check:
            // If last.second == INT_MAX, it cannot be adjacent to anything valid since curr.first <= INT_MAX,
            // so only overlap matters.
            
            bool should_merge = false;
            if (curr.first <= last.second) {
                should_merge = true;
            } else if (last.second != INT_MAX && curr.first == last.second + 1) {
                should_merge = true;
            }

            if (should_merge) {
                if (curr.second > last.second) {
                    last.second = curr.second;
                }
            } else {
                merged.push_back(curr);
            }
        }
    }

    for (const auto& p : merged) {
        std::cout << p.first << ' ' << p.second << '\n';
    }

    return 0;
}
