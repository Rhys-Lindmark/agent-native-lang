#include <iostream>
#include <vector>
#include <algorithm>

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);

    int n;
    std::cin >> n;

    std::vector<std::pair<int, int>> intervals;
    intervals.reserve(n);

    for (int i = 0; i < n; ++i) {
        int a, b;
        std::cin >> a >> b;
        intervals.emplace_back(a, b);
    }

    if (intervals.empty()) {
        return 0;
    }

    std::sort(intervals.begin(), intervals.end());

    std::vector<std::pair<int, int>> merged;
    merged.reserve(n);
    merged.push_back(intervals[0]);

    for (size_t i = 1; i < intervals.size(); ++i) {
        auto& last = merged.back();
        auto& curr = intervals[i];

        if (curr.first <= last.second + 1) {
            last.second = std::max(last.second, curr.second);
        } else {
            merged.push_back(curr);
        }
    }

    for (const auto& [a, b] : merged) {
        std::cout << a << ' ' << b << '\n';
    }

    return 0;
}
