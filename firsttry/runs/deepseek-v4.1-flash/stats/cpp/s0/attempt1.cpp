#include <iostream>
#include <string>
#include <vector>
#include <algorithm>
#include <numeric>
#include <cstdint>

static bool parse_int(const std::string& s, long long& out) {
    if (s.empty()) return false;
    size_t i = 0;
    bool neg = false;
    if (s[0] == '-') {
        neg = true;
        i = 1;
        if (i >= s.size()) return false;
    }
    // must have at least one digit
    if (i >= s.size()) return false;
    long long val = 0;
    bool overflow = false;
    for (; i < s.size(); ++i) {
        char c = s[i];
        if (c < '0' || c > '9') return false;
        int d = c - '0';
        if (val > (1000000000LL - d) / 10) {
            // could still be fine if we're going to negate? no: bound is on value
            overflow = true;
        }
        val = val * 10 + d;
        if (val > 1000000000LL) overflow = true;
    }
    if (overflow) return false;
    out = neg ? -val : val;
    if (out < -1000000000LL || out > 1000000000LL) return false;
    return true;
}

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);

    std::vector<long long> nums;
    std::string line;
    long long lineNo = 0;

    while (true) {
        // read a line; may lack trailing newline on last line
        if (!std::getline(std::cin, line)) {
            // check if there's leftover? getline returns false at EOF with nothing read
            break;
        }
        ++lineNo;
        if (line.empty()) continue;
        long long v;
        if (!parse_int(line, v)) {
            std::cout << "ERR " << lineNo << "\n";
            return 0;
        }
        nums.push_back(v);
    }

    if (nums.empty()) {
        std::cout << "EMPTY\n";
        return 0;
    }

    long long sum = 0;
    for (long long x : nums) sum += x;

    long long mn = nums[0], mx = nums[0];
    for (long long x : nums) {
        if (x < mn) mn = x;
        if (x > mx) mx = x;
    }

    std::vector<long long> sorted = nums;
    std::sort(sorted.begin(), sorted.end());
    long long cnt = (long long)sorted.size();
    long long median = sorted[(cnt - 1) / 2];

    // mean = sum / cnt, reduced
    long long p = sum;
    long long q = cnt;
    long long g = std::gcd(p < 0 ? -p : p, q);
    if (g == 0) g = 1;
    p /= g;
    q /= g;
    if (q < 0) { q = -q; p = -p; }

    std::cout << "sum " << sum << "\n";
    std::cout << "min " << mn << " max " << mx << "\n";
    std::cout << "median " << median << "\n";
    std::cout << "mean " << p << "/" << q << "\n";

    return 0;
}
