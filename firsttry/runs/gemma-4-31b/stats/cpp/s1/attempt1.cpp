#include <iostream>
#include <string>
#include <vector>
#include <algorithm>
#include <numeric>

/**
 * Problem: Summary Statistics
 * Constraints: -10^9 <= v <= 10^9, max 100,000 lines.
 * C++20, g++ -std=c++20 -O2.
 */

long long gcd(long long a, long long b) {
    while (b) {
        a %= b;
        std::swap(a, b);
    }
    return a;
}

int main() {
    std::ios_base::sync_with_stdio(false);
    std::cin.tie(NULL);

    std::string line;
    std::vector<long long> vals;
    int line_count = 0;

    while (std::getline(std::cin, line)) {
        line_count++;
        if (line.empty()) continue;

        bool possible = true;
        size_t start = 0;
        bool negative = false;

        if (line[0] == '-') {
            negative = true;
            start = 1;
            if (line.length() == 1) possible = false; // Only '-' is invalid
        }

        if (possible) {
            for (size_t i = start; i < line.length(); ++i) {
                if (!std::isdigit(static_cast<unsigned char>(line[i]))) {
                    possible = false;
                    break;
                }
            }
        }

        if (!possible) {
            std::cout << "ERR " << line_count << "\n";
            return 0;
        }

        try {
            // Use stoll to handle potential overflow before checking range
            // but the problem specifies -10^9 to 10^9, which fits in long long.
            // We must check if the string represents a number within the range.
            std::string num_part = line.substr(start);
            
            // Check for leading zeros/length to avoid overflow before stoll
            // 10^9 is 10 digits. If it's > 11 digits, it's definitely out of range.
            if (num_part.length() > 11) {
                std::cout << "ERR " << line_count << "\n";
                return 0;
            }

            long long v = std::stoll(line);
            if (v < -1000000000LL || v > 1000000000LL) {
                std::cout << "ERR " << line_count << "\n";
                return 0;
            }
            vals.push_back(v);
        } catch (...) {
            std::cout << "ERR " << line_count << "\n";
            return 0;
        }
    }

    if (vals.empty()) {
        // Only print EMPTY if no integers were found (and no errors occurred)
        // Note: The problem says "if there are no integers", 
        // which happens if all lines were empty or input was empty.
        std::cout << "EMPTY\n";
        return 0;
    }

    long long sum = 0;
    long long min_v = vals[0];
    long long max_v = vals[0];

    for (long long v : vals) {
        sum += v;
        if (v < min_v) min_v = v;
        if (v > max_v) max_v = v;
    }

    std::sort(vals.begin(), vals.end());
    long long median = vals[(vals.size() - 1) / 2];

    // Mean as reduced fraction p/q
    long long p = sum;
    long long q = static_cast<long long>(vals.size());
    
    if (p == 0) {
        p = 0;
        q = 1;
    } else {
        long long common = gcd(std::abs(p), std::abs(q));
        p /= common;
        q /= common;
        if (q < 0) { // Ensure q >= 1
            p = -p;
            q = -q;
        }
    }

    std::cout << "sum " << sum << "\n";
    std::cout << "min " << min_v << " max " << max_v << "\n";
    std::cout << "median " << median << "\n";
    std::cout << "mean " << p << "/" << q << "\n";

    return 0;
}

