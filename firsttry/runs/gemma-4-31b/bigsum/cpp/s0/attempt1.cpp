#include <iostream>
#include <string>
#include <vector>
#include <algorithm>

using namespace std;

struct BigInt {
    bool neg;
    vector<int> digits;
    static const int BASE = 1e9;

    BigInt(long long v = 0) {
        if (v == 0) {
            neg = false;
            digits = {0};
        } else {
            neg = v < 0;
            if (v < 0) v = -v;
            digits.clear();
            while (v > 0) {
                digits.push_back(v % BASE);
                v /= BASE;
            }
        }
    }

    BigInt(string s) {
        if (s.empty()) { neg = false; digits = {0}; return; }
        neg = (s[0] == '-');
        int start = neg ? 1 : 0;
        digits.clear();
        for (int i = s.size() - 1; i >= start; i -= 9) {
            int val = 0;
            for (int j = max(start, i - 8); j <= i; ++j)
                val = val * 10 + (s[j] - '0');
            digits.push_back(val);
        }
        trim();
    }

    void trim() {
        while (digits.size() > 1 && digits.back() == 0) digits.pop_back();
        if (digits.empty()) { digits = {0}; neg = false; }
        if (digits.size() == 1 && digits[0] == 0) neg = false;
    }

    bool is_less_abs(const BigInt& other) const {
        if (digits.size() != other.digits.size()) return digits.size() < other.digits.size();
        for (int i = digits.size() - 1; i >= 0; i--)
            if (digits[i] != other.digits[i]) return digits[i] < other.digits[i];
        return false;
    }

    BigInt operator+(const BigInt& other) const {
        if (neg == other.neg) {
            BigInt res;
            res.neg = neg;
            res.digits.clear();
            int carry = 0;
            for (size_t i = 0; i < max(digits.size(), other.digits.size()) || carry; ++i) {
                long long cur = carry + (i < digits.size() ? digits[i] : 0) + (i < other.digits.size() ? other.digits[i] : 0);
                res.digits.push_back(cur % BASE);
                carry = cur / BASE;
            }
            res.trim();
            return res;
        }
        return *this - BigInt(-other);
    }

    BigInt operator-(const BigInt& other) const {
        if (neg != other.neg) return *this + BigInt(-other);
        if (is_less_abs(other)) {
            BigInt res = other - *this;
            res.neg = !neg;
            res.trim();
            return res;
        }
        BigInt res;
        res.neg = neg;
        res.digits.clear();
        int borrow = 0;
        for (size_t i = 0; i < digits.size(); ++i) {
            long long cur = digits[i] - borrow - (i < other.digits.size() ? other.digits[i] : 0);
            borrow = cur < 0;
            if (borrow) cur += BASE;
            res.digits.push_back(cur);
        }
        res.trim();
        return res;
    }

    BigInt operator-() const {
        BigInt res = *this;
        if (res.digits.size() > 1 || res.digits[0] != 0) res.neg = !res.neg;
        return res;
    }

    bool operator<(const BigInt& other) const {
        if (neg != other.neg) return neg;
        if (neg) return other.is_less_abs(*this);
        return is_less_abs(other);
    }

    string to_string() const {
        if (digits.empty() || (digits.size() == 1 && digits[0] == 0)) return "0";
        string s = neg ? "-" : "";
        s += std::to_string(digits.back());
        for (int i = (int)digits.size() - 2; i >= 0; i--) {
            string t = std::to_string(digits[i]);
            s += string(9 - t.size(), '0') + t;
        }
        return s;
    }
};

int main() {
    ios_base::sync_with_stdio(false);
    cin.tie(NULL);

    string line;
    BigInt total_sum(0);
    BigInt max_prefix(0);
    BigInt current_prefix(0);
    bool has_input = false;

    while (cin >> line) {
        has_input = true;
        BigInt val(line);
        current_prefix = current_prefix + val;
        if (max_prefix < current_prefix) {
            max_prefix = current_prefix;
        }
        total_sum = total_sum + val;
    }

    if (!has_input) {
        cout << "0\n0" << endl;
    } else {
        cout << total_sum.to_string() << "\n" << max_prefix.to_string() << endl;
    }

    return 0;
}
