#include <iostream>
#include <vector>
#include <algorithm>
#include <climits>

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
            // Overlap: curr.first <= last.second
            // Adjacent: curr.first == last.second + 1
            // Combined condition without overflow risk:
            // If curr.first > last.second, check if curr.first - last.second == 1
            bool should_merge = false;
            if (curr.first <= last.second) {
                should_merge = true;
            } else if (curr.first - last.second == 1) {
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
