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
    intervals.reserve(n);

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

    if (n == 0) {
        return 0;
    }

    std::sort(intervals.begin(), intervals.end());

    std::vector<std::pair<long long, long long>> merged;
    merged.reserve(n);

    for (const auto& iv : intervals) {
        if (!merged.empty() && iv.first <= merged.back().second + 1) {
            if (iv.second > merged.back().second) {
                merged.back().second = iv.second;
            }
        } else {
            merged.push_back(iv);
        }
    }

    for (const auto& iv : merged) {
        std::cout << iv.first << ' ' << iv.second << '\n';
    }

    return 0;
}
