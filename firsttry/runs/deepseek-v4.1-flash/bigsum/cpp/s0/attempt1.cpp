#include <iostream>
#include <string>
#include <vector>
#include <algorithm>

// Simple big integer for exact sums, sufficient for |sum| <= 10^23.
struct BigInt {
    // sign: -1, 0, 1
    int sign = 0;
    std::vector<int> digits; // base 10^9, little-endian, only valid if sign != 0
    static const int BASE = 1000000000;

    static BigInt fromString(const std::string& s) {
        BigInt r;
        size_t i = 0;
        int sg = 1;
        if (i < s.size() && (s[i] == '-' || s[i] == '+')) {
            if (s[i] == '-') sg = -1;
            i++;
        }
        std::string d;
        for (; i < s.size(); i++) {
            if (s[i] >= '0' && s[i] <= '9') d.push_back(s[i]);
        }
        // strip leading zeros
        size_t p = 0;
        while (p < d.size() && d[p] == '0') p++;
        d = d.substr(p);
        if (d.empty()) {
            r.sign = 0;
            return r;
        }
        r.sign = sg;
        for (size_t j = d.size(); j > 0; ) {
            size_t start = (j >= 9) ? j - 9 : 0;
            int val = 0;
            for (size_t k = start; k < j; k++) val = val * 10 + (d[k] - '0');
            r.digits.push_back(val);
            j = start;
        }
        return r;
    }

    static BigInt add(const BigInt& a, const BigInt& b) {
        if (a.sign == 0) return b;
        if (b.sign == 0) return a;
        if (a.sign == b.sign) {
            BigInt r;
            r.sign = a.sign;
            size_t n = std::max(a.digits.size(), b.digits.size());
            r.digits.assign(n + 1, 0);
            long long carry = 0;
            for (size_t i = 0; i < n; i++) {
                long long s = carry;
                if (i < a.digits.size()) s += a.digits[i];
                if (i < b.digits.size()) s += b.digits[i];
                r.digits[i] = (int)(s % BASE);
                carry = s / BASE;
            }
            r.digits[n] = (int)carry;
            while (r.digits.size() > 1 && r.digits.back() == 0) r.digits.pop_back();
            return r;
        }
        // different signs: subtract smaller magnitude from larger
        int cmp = cmpAbs(a, b);
        if (cmp == 0) return BigInt{};
        const BigInt* hi = &a, *lo = &b;
        int sgn = a.sign;
        if (cmp < 0) { hi = &b; lo = &a; sgn = b.sign; }
        BigInt r;
        r.sign = sgn;
        size_t n = hi->digits.size();
        r.digits.assign(n, 0);
        long long borrow = 0;
        for (size_t i = 0; i < n; i++) {
            long long s = (long long)hi->digits[i] - borrow;
            if (i < lo->digits.size()) s -= lo->digits[i];
            if (s < 0) { s += BASE; borrow = 1; }
            else borrow = 0;
            r.digits[i] = (int)s;
        }
        while (r.digits.size() > 1 && r.digits.back() == 0) r.digits.pop_back();
        return r;
    }

    static int cmpAbs(const BigInt& a, const BigInt& b) {
        if (a.digits.size() != b.digits.size())
            return a.digits.size() < b.digits.size() ? -1 : 1;
        for (size_t i = a.digits.size(); i > 0; i--) {
            if (a.digits[i-1] != b.digits[i-1])
                return a.digits[i-1] < b.digits[i-1] ? -1 : 1;
        }
        return 0;
    }

    std::string toString() const {
        if (sign == 0) return "0";
        std::string s;
        if (sign < 0) s.push_back('-');
        s += std::to_string(digits.back());
        for (size_t i = digits.size() - 1; i > 0; i--) {
            std::string part = std::to_string(digits[i-1]);
            s.append(9 - part.size(), '0');
            s += part;
        }
        return s;
    }
};

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);

    BigInt total;
    BigInt prefix;
    BigInt maxPrefix; // starts at 0

    std::string line;
    while (std::getline(std::cin, line)) {
        // ignore blank lines
        bool blank = true;
        for (char c : line) {
            if (c != ' ' && c != '\t' && c != '\r' && c != '\n') { blank = false; break; }
        }
        if (blank) continue;

        BigInt x = BigInt::fromString(line);
        total = BigInt::add(total, x);
        prefix = BigInt::add(prefix, x);
        if (BigInt::cmpAbs(prefix, maxPrefix) > 0 && prefix.sign > 0) {
            maxPrefix = prefix;
        } else if (prefix.sign > 0 && BigInt::cmpAbs(prefix, maxPrefix) == 0) {
            // equal magnitude and positive -> same
        }
    }

    std::cout << total.toString() << "\n";
    std::cout << maxPrefix.toString() << "\n";
    return 0;
}
