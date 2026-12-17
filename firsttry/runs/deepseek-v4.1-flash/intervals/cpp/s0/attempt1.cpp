#include <iostream>
#include <vector>
#include <algorithm>

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);

    long long n;
    if (!(std::cin >> n)) {
        std::cout << "ERR\n";
        return 0;
    }
    if (n < 0 || n > 100000) {
        std::cout << "ERR\n";
        return 0;
    }

    std::vector<std::pair<long long, long long>> intervals;
    intervals.reserve(static_cast<size_t>(n));

    for (long long i = 0; i < n; ++i) {
        long long a, b;
        if (!(std::cin >> a >> b)) {
            std::cout << "ERR\n";
            return 0;
        }
        if (a > b) {
            std::cout << "ERR\n";
            return 0;
        }
        intervals.emplace_back(a, b);
    }

    if (intervals.empty()) {
        return 0;
    }

    std::sort(intervals.begin(), intervals.end());

    long long curA = intervals[0].first;
    long long curB = intervals[0].second;

    for (size_t i = 1; i < intervals.size(); ++i) {
        long long a = intervals[i].first;
        long long b = intervals[i].second;

        // Merge if overlapping or adjacent: a <= curB + 1
        if (a <= curB + 1) {
            if (b > curB) curB = b;
        } else {
            std::cout << curA << ' ' << curB << '\n';
            curA = a;
            curB = b;
        }
    }
    std::cout << curA << ' ' << curB << '\n';

    return 0;
}
