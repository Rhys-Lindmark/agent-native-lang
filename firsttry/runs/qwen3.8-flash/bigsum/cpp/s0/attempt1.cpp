#include <iostream>
#include <string>
#include <vector>
#include <algorithm>
#include <cctype>
#include <sstream>

// Big integer class supporting addition, comparison, and string conversion.
// Handles arbitrary precision integers (positive, negative, zero).
class BigInt {
public:
    std::vector<int> digits; // little-endian, base 10^9 or just base 10 for simplicity? Let's use base 10^9 for efficiency but base 10 is simpler for correctness given constraints.
    // Actually, with up to 100k numbers of magnitude 1e18, the sum can have at most ~24 digits per number * 100k = huge. 
    // Wait, |x| <= 1e18, so each x has at most 19 digits. Sum of 100,000 such numbers has at most 19 + log10(100000) ≈ 24 digits.
    // So a simple vector<int> with base 10 is more than enough and very easy to implement correctly.
    
    bool negative;

    BigInt() : negative(false), digits({0}) {}

    BigInt(long long val) {
        if (val == 0) {
            negative = false;
            digits = {0};
        } else if (val > 0) {
            negative = false;
            while (val > 0) {
                digits.push_back(val % 10);
                val /= 10;
            }
        } else {
            negative = true;
            // Be careful with LLONG_MIN
            unsigned long long uval = -(unsigned long long)val;
            while (uval > 0) {
                digits.push_back(uval % 10);
                uval /= 10;
            }
        }
    }

    // Parse from string
    static BigInt fromString(const std::string& s) {
        BigInt result;
        if (s.empty()) return result;
        
        int start = 0;
        bool neg = false;
        if (s[0] == '-') {
            neg = true;
            start = 1;
        } else if (s[0] == '+') {
            start = 1;
        }

        // Skip leading zeros
        while (start < (int)s.size() && s[start] == '0') {
            start++;
        }

        if (start >= (int)s.size()) {
            // Number is zero
            result.negative = false;
            result.digits = {0};
            return result;
        }

        result.negative = neg;
        result.digits.clear();
        for (int i = s.size() - 1; i >= start; --i) {
            result.digits.push_back(s[i] - '0');
        }
        return result;
    }

    // Helper to remove leading zeros from internal representation
    void trim() {
        while (digits.size() > 1 && digits.back() == 0) {
            digits.pop_back();
        }
        if (digits.size() == 1 && digits[0] == 0) {
            negative = false;
        }
    }

    // Compare absolute values
    // Returns -1 if |a| < |b|, 0 if equal, 1 if |a| > |b|
    static int compareAbs(const BigInt& a, const BigInt& b) {
        if (a.digits.size() != b.digits.size()) {
            return a.digits.size() < b.digits.size() ? -1 : 1;
        }
        for (int i = a.digits.size() - 1; i >= 0; --i) {
            if (a.digits[i] != b.digits[i]) {
                return a.digits[i] < b.digits[i] ? -1 : 1;
            }
        }
        return 0;
    }

    // Add absolute values
    static BigInt addAbs(const BigInt& a, const BigInt& b) {
        BigInt res;
        res.negative = false;
        int carry = 0;
        size_t maxLen = std::max(a.digits.size(), b.digits.size());
        res.digits.resize(maxLen + 1);
        
        for (size_t i = 0; i < maxLen || carry; ++i) {
            int da = (i < a.digits.size()) ? a.digits[i] : 0;
            int db = (i < b.digits.size()) ? b.digits[i] : 0;
            int sum = da + db + carry;
            res.digits[i] = sum % 10;
            carry = sum / 10;
        }
        if (res.digits.size() > 1 && res.digits.back() == 0) {
             // This logic is handled by trim usually, but let's be safe
        }
        res.trim();
        return res;
    }

    // Subtract absolute values: assumes |a| >= |b|
    static BigInt subAbs(const BigInt& a, const BigInt& b) {
        BigInt res;
        res.negative = false;
        int borrow = 0;
        res.digits.resize(a.digits.size());
        
        for (size_t i = 0; i < a.digits.size(); ++i) {
            int da = a.digits[i];
            int db = (i < b.digits.size()) ? b.digits[i] : 0;
            int diff = da - db - borrow;
            if (diff < 0) {
                diff += 10;
                borrow = 1;
            } else {
                borrow = 0;
            }
            res.digits[i] = diff;
        }
        res.trim();
        return res;
    }

    friend BigInt operator+(const BigInt& a, const BigInt& b) {
        if (a.negative == b.negative) {
            BigInt res = addAbs(a, b);
            res.negative = a.negative;
            if (res.isZero()) res.negative = false;
            return res;
        } else {
            int cmp = compareAbs(a, b);
            if (cmp == 0) {
                return BigInt(); // Zero
            } else if (cmp > 0) {
                BigInt res = subAbs(a, b);
                res.negative = a.negative;
                return res;
            } else {
                BigInt res = subAbs(b, a);
                res.negative = b.negative;
                return res;
            }
        }
    }

    bool isZero() const {
        return digits.size() == 1 && digits[0] == 0;
    }

    // Comparison operators
    bool operator<(const BigInt& other) const {
        if (negative != other.negative) {
            return negative; // negative < positive
        }
        if (negative) {
            // Both negative: larger abs value means smaller number
            return compareAbs(*this, other) > 0;
        } else {
            // Both positive
            return compareAbs(*this, other) < 0;
        }
    }

    bool operator>(const BigInt& other) const {
        return other < *this;
    }

    bool operator<=(const BigInt& other) const {
        return !(other < *this);
    }

    bool operator>=(const BigInt& other) const {
        return !(*this < other);
    }

    std::string toString() const {
        if (isZero()) return "0";
        std::string s;
        if (negative) s += "-";
        for (int i = digits.size() - 1; i >= 0; --i) {
            s += char('0' + digits[i]);
        }
        return s;
    }
};

std::ostream& operator<<(std::ostream& os, const BigInt& bi) {
    os << bi.toString();
    return os;
}

int main() {
    std::ios_base::sync_with_stdio(false);
    std::cin.tie(NULL);

    std::string line;
    BigInt totalSum;
    BigInt currentPrefixSum;
    BigInt maxPrefixSum; // initialized to 0

    while (std::getline(std::cin, line)) {
        // Ignore blank lines
        if (line.empty()) continue;
        
        // Trim whitespace just in case
        size_t first = line.find_first_not_of(" \t\r\n");
        if (first == std::string::npos) continue;
        size_t last = line.find_last_not_of(" \t\r\n");
        std::string trimmed = line.substr(first, last - first + 1);

        if (trimmed.empty()) continue;

        try {
            BigInt num = BigInt::fromString(trimmed);
            
            totalSum = totalSum + num;
            currentPrefixSum = currentPrefixSum + num;
            
            if (currentPrefixSum > maxPrefixSum) {
                maxPrefixSum = currentPrefixSum;
            }
        } catch (...) {
            // According to problem statement, input is valid integers.
            // But we should handle potential parsing errors gracefully if needed.
            // The problem says "ignore blank lines", implying other lines are integers.
        }
    }

    std::cout << totalSum.toString() << "\n";
    std::cout << maxPrefixSum.toString() << "\n";

    return 0;
}
