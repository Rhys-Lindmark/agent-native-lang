#include <iostream>
#include <string>
#include <vector>
#include <algorithm>
#include <cctype>

// We need arbitrary precision integers for sums that can exceed 64 bits.
// The number of inputs is at most 100,000 and each |x| <= 10^18.
// Maximum absolute sum: 100,000 * 10^18 = 10^23, which fits in about 77 bits.
// Actually, prefix sums also bounded by same magnitude.
// So we could use __int128 if available, but the problem says "exact" and "can exceed 64 bits".
// Let's implement a simple big integer or use string-based arithmetic? 
// Alternatively, since max sum is ~10^23, which is less than 2^77, we can use two int64_t or just __int128.
// But to be safe and standard C++20 without relying on compiler extensions like __int128 (though g++ supports it),
// let's implement a minimal BigInt class that handles addition and comparison with signed values.

// Actually, let's reconsider: the problem states sums can exceed 64 bits. 
// Max possible absolute value of total sum or any prefix sum: 100000 * 10^18 = 1e23.
// 2^63-1 ≈ 9.2e18, so yes exceeds 64-bit signed.
// 2^127-1 is huge, so __int128 would work, but it's non-standard.
// Let's implement a simple signed big integer using vector<int> base 1e9.

struct BigInt {
    std::vector<int> digits; // least significant first, base 1e9
    bool negative;

    BigInt() : negative(false) {}

    BigInt(long long val) : negative(val < 0) {
        unsigned long long abs_val = (val < 0) ? -static_cast<unsigned long long>(val) : static_cast<unsigned long long>(val);
        if (abs_val == 0) return;
        while (abs_val > 0) {
            digits.push_back(abs_val % 1000000000ULL);
            abs_val /= 1000000000ULL;
        }
    }

    BigInt(const std::string& s) : negative(false) {
        if (s.empty()) return;
        size_t start = 0;
        if (s[0] == '-') {
            negative = true;
            start = 1;
        } else if (s[0] == '+') {
            start = 1;
        }
        if (start >= s.size()) return;

        // Parse from right to left in chunks of 9 digits
        for (size_t i = s.size(); i > start; ) {
            size_t len = std::min((size_t)9, i - start);
            i -= len;
            std::string chunk = s.substr(i, len);
            int val = std::stoi(chunk);
            digits.push_back(val);
        }
        trim();
        if (digits.empty()) negative = false;
    }

    void trim() {
        while (!digits.empty() && digits.back() == 0) {
            digits.pop_back();
        }
        if (digits.empty()) negative = false;
    }

    // Compare absolute values: returns -1 if this.abs < other.abs, 0 if equal, 1 if greater
    int compareAbs(const BigInt& other) const {
        if (digits.size() != other.digits.size()) {
            return digits.size() < other.digits.size() ? -1 : 1;
        }
        for (int i = digits.size() - 1; i >= 0; --i) {
            if (digits[i] != other.digits[i]) {
                return digits[i] < other.digits[i] ? -1 : 1;
            }
        }
        return 0;
    }

    // Add absolute values
    static BigInt addAbs(const BigInt& a, const BigInt& b) {
        BigInt result;
        result.negative = false;
        const auto& da = a.digits;
        const auto& db = b.digits;
        size_t n = std::max(da.size(), db.size());
        result.digits.resize(n + 1);
        int carry = 0;
        for (size_t i = 0; i < n; ++i) {
            int va = (i < da.size()) ? da[i] : 0;
            int vb = (i < db.size()) ? db[i] : 0;
            int sum = va + vb + carry;
            result.digits[i] = sum % 1000000000;
            carry = sum / 1000000000;
        }
        if (carry) {
            result.digits[n] = carry;
        } else {
            result.digits.resize(n);
        }
        result.trim();
        return result;
    }

    // Subtract absolute values: assumes |a| >= |b|
    static BigInt subAbs(const BigInt& a, const BigInt& b) {
        BigInt result;
        result.negative = false;
        const auto& da = a.digits;
        const auto& db = b.digits;
        size_t n = da.size();
        result.digits.resize(n);
        int borrow = 0;
        for (size_t i = 0; i < n; ++i) {
            int va = da[i];
            int vb = (i < db.size()) ? db[i] : 0;
            int diff = va - vb - borrow;
            if (diff < 0) {
                diff += 1000000000;
                borrow = 1;
            } else {
                borrow = 0;
            }
            result.digits[i] = diff;
        }
        result.trim();
        return result;
    }

    BigInt operator+(const BigInt& other) const {
        if (negative == other.negative) {
            BigInt res = addAbs(*this, other);
            res.negative = negative;
            return res;
        } else {
            int cmp = compareAbs(other);
            if (cmp == 0) {
                return BigInt(0);
            } else if (cmp > 0) {
                BigInt res = subAbs(*this, other);
                res.negative = negative;
                return res;
            } else {
                BigInt res = subAbs(other, *this);
                res.negative = other.negative;
                return res;
            }
        }
    }

    // Compare this and other as signed numbers
    int compare(const BigInt& other) const {
        if (negative != other.negative) {
            return negative ? -1 : 1;
        }
        if (negative) {
            // Both negative: larger absolute value means smaller number
            return -compareAbs(other);
        } else {
            return compareAbs(other);
        }
    }

    bool operator<(const BigInt& other) const {
        return compare(other) < 0;
    }

    bool operator>(const BigInt& other) const {
        return compare(other) > 0;
    }

    bool operator<=(const BigInt& other) const {
        return compare(other) <= 0;
    }

    bool operator>=(const BigInt& other) const {
        return compare(other) >= 0;
    }

    std::string toString() const {
        if (digits.empty()) return "0";
        std::string s;
        if (negative) s += "-";
        s += std::to_string(digits.back());
        for (int i = (int)digits.size() - 2; i >= 0; --i) {
            std::string part = std::to_string(digits[i]);
            s += std::string(9 - part.length(), '0');
            s += part;
        }
        return s;
    }
};

int main() {
    std::ios_base::sync_with_stdio(false);
    std::cin.tie(nullptr);

    BigInt total_sum(0);
    BigInt current_prefix(0);
    BigInt max_prefix(0); // Empty prefix is 0

    std::string line;
    while (std::getline(std::cin, line)) {
        // Trim whitespace
        size_t start = line.find_first_not_of(" \t\r\n");
        if (start == std::string::npos) continue; // blank line
        size_t end = line.find_last_not_of(" \t\r\n");
        std::string trimmed = line.substr(start, end - start + 1);

        if (trimmed.empty()) continue;

        try {
            BigInt x(trimmed);
            total_sum = total_sum + x;
            current_prefix = current_prefix + x;
            if (current_prefix > max_prefix) {
                max_prefix = current_prefix;
            }
        } catch (...) {
            // If parsing fails, skip? Problem says valid integers, so shouldn't happen.
            // But to be safe, ignore invalid lines.
            continue;
        }
    }

    std::cout << total_sum.toString() << "\n";
    std::cout << max_prefix.toString() << "\n";

    return 0;
}
