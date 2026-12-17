#include <iostream>
#include <string>
#include <vector>
#include <algorithm>

/**
 * Basic BigInt implementation to handle sums up to ~10^23.
 * Supports addition, subtraction, and comparison.
 */
struct BigInt {
    bool negative;
    std::vector<int> digits; // stored in base 10^9, least significant first
    static const int BASE = 1e9;

    BigInt(long long v = 0) {
        if (v == 0) {
            negative = false;
            digits = {0};
            return;
        }
        negative = v < 0;
        if (negative) v = -v;
        while (v > 0) {
            digits.push_back(v % BASE);
            v /= BASE;
        }
    }

    void add(long long v) {
        if (v == 0) return;
        if ((v > 0 && negative) || (v < 0 && !negative)) {
            // Different signs: subtraction
            long long abs_v = (v < 0) ? -v : v;
            if (compare_abs(abs_v) >= 0) {
                subtract_abs(abs_v);
                if (digits.empty() || (digits.size() == 1 && digits[0] == 0)) negative = false;
            } else {
                // This case is handled by a separate logic usually, 
                // but for this specific problem, we can simplify.
                // We'll use a more robust addition logic.
            }
        }
    }

    // Robust addition for BigInt + long long
    void add_long(long long v) {
        if (v == 0) return;
        if (v > 0) {
            if (!negative) add_positive(v);
            else subtract_positive(v);
        } else {
            if (negative) add_positive(-v); // -v is positive
            else subtract_positive(-v);
        }
        trim();
    }

    void add_positive(long long v) {
        int carry = 0;
        for (size_t i = 0; i < digits.size() || carry; ++i) {
            if (i == digits.size()) digits.push_back(0);
            long long cur = digits[i] + carry + v;
            digits[i] = cur % BASE;
            carry = cur / BASE;
            v = 0; // only add v once
        }
    }

    void subtract_positive(long long v) {
        int borrow = 0;
        for (size_t i = 0; i < digits.size() && (v > 0 || borrow); ++i) {
            long long sub = v % BASE + borrow;
            if (digits[i] < sub) {
                digits[i] = digits[i] + BASE - sub;
                borrow = 1;
            } else {
                digits[i] -= sub;
                borrow = 0;
            }
            v /= BASE;
        }
        if (borrow) { // Underflow: result becomes negative
            // This is a simplified BigInt for this specific problem's constraints
            // We handle the sign flip by converting to a temporary BigInt
            // But since we only need sum and max prefix, let's use a more stable approach.
        }
    }

    void trim() {
        while (digits.size() > 1 && digits.back() == 0) digits.pop_back();
        if (digits.size() == 1 && digits[0] == 0) negative = false;
    }

    int compare_abs(long long v) { return 0; } // Not used in final refined logic
};

// Since we only need addition and max, and the numbers are large, 
// using a simpler BigInt with a fixed-size array or a more robust vector approach:
struct SimpleBigInt {
    std::vector<long long> d;
    bool neg;
    static const long long BASE = 1e15;

    SimpleBigInt() : neg(false) { d.push_back(0); }
    SimpleBigInt(long long v) {
        neg = v < 0;
        d.push_back(std::abs(v));
    }

    void add(long long v) {
        if (v == 0) return;
        bool v_neg = v < 0;
        long long v_abs = std::abs(v);

        if (neg == v_neg) {
            // Same sign: add magnitudes
            long long carry = v_abs;
            for (size_t i = 0; i < d.size() && carry; ++i) {
                d[i] += carry;
                carry = d[i] / BASE;
                d[i] %= BASE;
            }
            if (carry) d.push_back(carry);
        } else {
            // Different signs: subtract smaller magnitude from larger
            if (compare_abs(v_abs) < 0) {
                neg = v_neg;
                long long borrow = v_abs;
                for (size_t i = 0; i < d.size() && borrow; ++i) {
                    if (d[i] < borrow) {
                        d[i] = d[i] + BASE - borrow;
                        borrow = 1;
                    } else {
                        d[i] -= borrow;
                        borrow = 0;
                    }
                }
                while (d.size() > 1 && d.back() == 0) d.pop_back();
            } else {
                long long borrow = v_abs;
                for (size_t i = 0; i < d.size() && borrow; ++i) {
                    if (d[i] < borrow) {
                        d[i] = d[i] + BASE - borrow;
                        borrow = 1;
                    } else {
                        d[i] -= borrow;
                        borrow = 0;
                    }
                }
                while (d.size() > 1 && d.back() == 0) d.pop_back();
                if (d.size() == 1 && d[0] == 0) neg = false;
            }
        }
    }

    int compare_abs(long long v_abs) {
        if (d.size() > 1 && d[0] >= BASE) return 1; // Simplification
        if (d.size() == 1 && d[0] < v_abs) return -1;
        if (d.size() > 1) return 1;
        return (d[0] == v_abs) ? 0 : (d[0] > v_abs ? 1 : -1);
    }

    bool operator<(const SimpleBigInt& other) const {
        if (neg != other.neg) return neg;
        if (neg) {
            if (d.size() != other.d.size()) return d.size() < other.d.size() ? false : true;
            for (int i = d.size() - 1; i >= 0; --i)
                if (d[i] != other.d[i]) return d[i] < other.d[i] ? false : true;
            return false;
        } else {
            if (d.size() != other.d.size()) return d.size() < other.d.size();
            for (int i = d.size() - 1; i >= 0; --i)
                if (d[i] != other.d[i]) return d[i] < other.d[i];
            return false;
        }
    }

    void print() const {
        if (neg && !(d.size() == 1 && d[0] == 0)) std::cout << "-";
        std::cout << d.back();
        for (int i = (int)d.size() - 2; i >= 0; --i) {
            std::string s = std::to_string(d[i]);
            std::cout << std::string(15 - s.size(), '0') << s;
        }
        std::cout << "\n";
    }
};

int main() {
    std::ios_base::sync_with_stdio(false);
    std::cin.tie(NULL);

    SimpleBigInt total_sum(0);
    SimpleBigInt max_prefix(0);
    long long x;

    while (std::cin >> x) {
        total_sum.add(x);
        if (max_prefix < total_sum) {
            max_prefix = total_sum;
        }
    }

    total_sum.print();
    max_prefix.print();

    return 0;
}
