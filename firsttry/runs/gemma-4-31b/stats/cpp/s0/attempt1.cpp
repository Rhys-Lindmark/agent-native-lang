#include <iostream>
#include <string>
#include <vector>
#include <algorithm>
#include <numeric>

/**
 * Problem: Summary Statistics
 * Requirements: C++20, g++ -std=c++20 -O2
 * Constraints: -10^9 <= v <= 10^9, max 100,000 lines.
 */

typedef long long ll;

ll gcd(ll a, ll b) {
    while (b) {
        a %= b;
        std::swap(a, b);
    }
    return a;
}

bool isValidInteger(const std::string& s, ll& val) {
    if (s.empty()) return true; // Handled as empty line in main loop
    
    size_t start = 0;
    bool negative = false;
    if (s[0] == '-') {
        negative = true;
        start = 1;
        if (s.length() == 1) return false; // Just a '-' is invalid
    }

    // Check if all remaining characters are digits
    for (size_t i = start; i < s.length(); ++i) {
        if (!std::isdigit(s[i])) return false;
    }

    // Convert to number and check range
    try {
        // Using stoll to handle potential overflow before range check
        // However, a simple loop is safer to ensure no trailing garbage
        ll num = 0;
        for (size_t i = start; i < s.length(); ++i) {
            num = num * 10 + (s[i] - '0');
            if (num > 1000000000LL && !negative) throw std::out_of_range(""); 
            // This is a rough check; we need to be careful with negative limits
        }
        
        val = negative ? -num : num;
        if (val < -1000000000LL || val > 1000000000LL) return false;
    } catch (...) {
        return false;
    }

    return true;
}

int main() {
    std::ios_base::sync_with_stdio(false);
    std::cin.tie(NULL);

    std::string line;
    std::vector<ll> numbers;
    int lineCount = 0;

    while (std::getline(std::cin, line)) {
        lineCount++;
        if (line.empty()) continue;

        ll val;
        // The problem states "optional - followed by one or more decimal digits"
        // and "no spaces or other characters".
        if (!isValidInteger(line, val)) {
            std::cout << "ERR " << lineCount << std::endl;
            return 0;
        }
        numbers.push_back(val);
    }

    if (numbers.empty()) {
        std::cout << "EMPTY" << std::endl;
        return 0;
    }

    std::sort(numbers.begin(), numbers.end());

    ll sum = 0;
    for (ll x : numbers) sum += x;

    ll minVal = numbers.front();
    ll maxVal = numbers.back();
    ll median = numbers[(numbers.size() - 1) / 2];

    // Fraction reduction for mean
    ll p = sum;
    ll q = (ll)numbers.size();
    ll common = std::abs(gcd(p, q));
    p /= common;
    q /= common;

    std::cout << "sum " << sum << "\n";
    std::cout << "min " << minVal << " max " << maxVal << "\n";
    std::cout << "median " << median << "\n";
    std::cout << "mean " << p << "/" << q << std::endl;

    return 0;
}

