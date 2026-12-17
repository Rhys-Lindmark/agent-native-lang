#include <iostream>
#include <string>
#include <vector>
#include <cstdint>
#include <algorithm>

// Simple big integer implementation for sum and prefix sums.
// We only need addition and comparison with zero, plus printing.
struct BigInt {
    // sign: true = non-negative, false = negative. Zero has sign true.
    bool nonneg = true;
    std::vector<uint32_t> mag; // little-endian base 10^9

    static constexpr uint32_t BASE = 1000000000u;

    void trim() {
        while (!mag.empty() && mag.back() == 0) mag.pop_back();
        if (mag.empty()) nonneg = true;
    }

    bool isZero() const { return mag.empty(); }

    // Compare absolute values
    static int cmpAbs(const BigInt& a, const BigInt& b) {
        if (a.mag.size() != b.mag.size()) return a.mag.size() < b.mag.size() ? -1 : 1;
        for (size_t i = a.mag.size(); i-- > 0;) {
            if (a.mag[i] != b.mag[i]) return a.mag[i] < b.mag[i] ? -1 : 1;
        }
        return 0;
    }

    // Compare signed values: returns -1, 0, 1
    static int cmp(const BigInt& a, const BigInt& b) {
        if (a.nonneg != b.nonneg) return a.nonneg ? 1 : -1;
        int c = cmpAbs(a, b);
        return a.nonneg ? c : -c;
    }

    static BigInt fromInt(int64_t v) {
        BigInt r;
        if (v == 0) return r;
        r.nonneg = v >= 0;
        uint64_t u = v >= 0 ? (uint64_t)v : (uint64_t)(-(v + 1)) + 1;
        while (u > 0) {
            r.mag.push_back((uint32_t)(u % BASE));
            u /= BASE;
        }
        return r;
    }

    // Add absolute values
    static BigInt addAbs(const BigInt& a, const BigInt& b) {
        BigInt r;
        size_t n = std::max(a.mag.size(), b.mag.size());
        r.mag.resize(n);
        uint64_t carry = 0;
        for (size_t i = 0; i < n; i++) {
            uint64_t s = carry;
            if (i < a.mag.size()) s += a.mag[i];
            if (i < b.mag.size()) s += b.mag[i];
            r.mag[i] = (uint32_t)(s % BASE);
            carry = s / BASE;
        }
        if (carry) r.mag.push_back((uint32_t)carry);
        return r;
    }

    // Subtract absolute values: assumes |a| >= |b|
    static BigInt subAbs(const BigInt& a, const BigInt& b) {
        BigInt r;
        r.mag.resize(a.mag.size());
        int64_t borrow = 0;
        for (size_t i = 0; i < a.mag.size(); i++) {
            int64_t s = (int64_t)a.mag[i] - borrow - (i < b.mag.size() ? (int64_t)b.mag[i] : 0);
            if (s < 0) { s += BASE; borrow = 1; }
            else borrow = 0;
            r.mag[i] = (uint32_t)s;
        }
        r.trim();
        return r;
    }

    static BigInt add(const BigInt& a, const BigInt& b) {
        if (a.nonneg == b.nonneg) {
            BigInt r = addAbs(a, b);
            r.nonneg = a.nonneg;
            r.trim();
            return r;
        }
        int c = cmpAbs(a, b);
        if (c == 0) return BigInt{};
        if (c > 0) {
            BigInt r = subAbs(a, b);
            r.nonneg = a.nonneg;
            return r;
        } else {
            BigInt r = subAbs(b, a);
            r.nonneg = b.nonneg;
            return r;
        }
    }

    // Add an int64 value
    static BigInt addInt(const BigInt& a, int64_t v) {
        return add(a, fromInt(v));
    }

    std::string toString() const {
        if (mag.empty()) return "0";
        std::string s;
        if (!nonneg) s.push_back('-');
        s += std::to_string(mag.back());
        for (size_t i = mag.size() - 1; i-- > 0;) {
            std::string part = std::to_string(mag[i]);
            s.append(9 - part.size(), '0');
            s += part;
        }
        return s;
    }
};

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);

    BigInt sum;
    BigInt prefix;
    BigInt maxPrefix; // starts at 0

    std::string line;
    while (std::getline(std::cin, line)) {
        // trim whitespace
        size_t start = 0, end = line.size();
        while (start < end && std::isspace((unsigned char)line[start])) start++;
        while (end > start && std::isspace((unsigned char)line[end - 1])) end--;
        if (start == end) continue;

        // parse integer possibly with sign
        bool neg = false;
        size_t i = start;
        if (line[i] == '+' || line[i] == '-') {
            neg = (line[i] == '-');
            i++;
        }
        // parse digits; value up to 10^18 fits in int64_t
        uint64_t val = 0;
        bool ok = false;
        for (; i < end; i++) {
            char c = line[i];
            if (c < '0' || c > '9') { ok = false; break; }
            val = val * 10 + (uint64_t)(c - '0');
            ok = true;
        }
        if (!ok) {
            std::cout << "ERR\n";
            return 0;
        }
        int64_t x = neg ? -(int64_t)val : (int64_t)val;

        sum = BigInt::addInt(sum, x);
        prefix = BigInt::addInt(prefix, x);
        if (BigInt::cmp(prefix, maxPrefix) > 0) {
            maxPrefix = prefix;
        }
    }

    std::cout << sum.toString() << "\n";
    std::cout << maxPrefix.toString() << "\n";
    return 0;
}
