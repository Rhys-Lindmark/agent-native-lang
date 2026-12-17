#include <iostream>
#include <vector>
#include <algorithm>

using namespace std;

int main() {
    ios_base::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    cin >> n;

    if (n <= 0) {
        return 0;
    }

    vector<pair<int, int>> intervals;
    for (int i = 0; i < n; ++i) {
        int a, b;
        cin >> a >> b;
        intervals.emplace_back(a, b);
    }

    sort(intervals.begin(), intervals.end());

    vector<pair<int, int>> merged;
    merged.push_back(intervals[0]);

    for (size_t i = 1; i < intervals.size(); ++i) {
        auto& last = merged.back();
        int a = intervals[i].first;
        int b = intervals[i].second;

        if (a <= last.second + 1) {
            last.second = max(last.second, b);
        } else {
            merged.emplace_back(a, b);
        }
    }

    for (const auto& interval : merged) {
        cout << interval.first << ' ' << interval.second << '\n';
    }

    return 0;
}
