#include <iostream>
#include <string>
#include <vector>
#include <algorithm>
#include <numeric>
#include <cstdint>

using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    vector<long long> nums;
    string line;
    long long lineNo = 0;
    bool error = false;
    long long errLine = 0;

    while (true) {
        bool got = static_cast<bool>(getline(cin, line));
        if (!got && line.empty() && cin.eof()) {
            break;
        }
        if (!got && !cin.eof()) break;
        ++lineNo;

        if (line.empty()) {
            if (!got) break;
            continue;
        }

        // Validate: optional '-' followed by one or more digits
        size_t i = 0;
        bool neg = false;
        if (line[0] == '-') {
            neg = true;
            i = 1;
        }
        if (i >= line.size()) {
            if (!error) { error = true; errLine = lineNo; }
            if (!got) break;
            continue;
        }
        bool ok = true;
        for (size_t j = i; j < line.size(); ++j) {
            if (line[j] < '0' || line[j] > '9') { ok = false; break; }
        }
        if (!ok) {
            if (!error) { error = true; errLine = lineNo; }
            if (!got) break;
            continue;
        }

        // Parse value, checking range
        long long val = 0;
        bool overflow = false;
        for (size_t j = i; j < line.size(); ++j) {
            int d = line[j] - '0';
            if (val > (1000000000LL - d) / 10) { overflow = true; break; }
            val = val * 10 + d;
        }
        if (neg) val = -val;
        if (overflow || val < -1000000000LL || val > 1000000000LL) {
            if (!error) { error = true; errLine = lineNo; }
            if (!got) break;
            continue;
        }

        if (!error) nums.push_back(val);
        if (!got) break;
    }

    if (error) {
        cout << "ERR " << errLine << "\n";
        return 0;
    }

    if (nums.empty()) {
        cout << "EMPTY\n";
        return 0;
    }

    long long sum = 0;
    for (long long v : nums) sum += v;

    long long mn = nums[0], mx = nums[0];
    for (long long v : nums) {
        if (v < mn) mn = v;
        if (v > mx) mx = v;
    }

    vector<long long> sorted = nums;
    sort(sorted.begin(), sorted.end());
    long long median = sorted[(sorted.size() - 1) / 2];

    // mean = sum / n, reduce
    long long n = static_cast<long long>(nums.size());
    long long p = sum, q = n;
    long long g = std::gcd(p < 0 ? -p : p, q);
    if (g == 0) g = 1;
    p /= g; q /= g;
    if (q < 0) { p = -p; q = -q; }

    cout << "sum " << sum << "\n";
    cout << "min " << mn << " max " << mx << "\n";
    cout << "median " << median << "\n";
    cout << "mean " << p << "/" << q << "\n";

    return 0;
}
