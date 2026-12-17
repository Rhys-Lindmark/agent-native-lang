#include <iostream>
#include <string>
#include <vector>
#include <algorithm>
#include <iomanip>

using namespace std;

struct BigInt {
    static const long long BASE = 1000000000;
    bool neg;
    vector<long long> digits;

    BigInt() : neg(false) { digits.push_back(0); }
    BigInt(long long v) {
        if (v == 0) {
            neg = false;
            digits.push_back(0);
        } else {
            neg = v < 0;
            unsigned long long abs_v = (v < 0) ? - (unsigned long long)v : (unsigned long long)v;
            while (abs_v > 0) {
                digits.push_back(abs_v % BASE);
                abs_v /= BASE;
            }
        }
    }

    void trim() {
        while (digits.size() > 1 && digits.back() == 0) digits.pop_back();
        if (digits.size() == 1 && digits[0] == 0) neg = false;
    }

    bool abs_less(const BigInt& other) const {
        if (digits.size() != other.digits.size()) return digits.size() < other.digits.size();
        for (int i = (int)digits.size() - 1; i >= 0; i--)
            if (digits[i] != other.digits[i]) return digits[i] < other.digits[i];
        return false;
    }

    void add_abs(const BigInt& other) {
        int n = max(digits.size(), other.digits.size());
        long long carry = 0;
        for (int i = 0; i < n || carry; i++) {
            if (i == digits.size()) digits.push_back(0);
            long long cur = digits[i] + carry + (i < other.digits.size() ? other.digits[i] : 0);
            digits[i] = cur % BASE;
            carry = cur / BASE;
        }
    }

    void sub_abs(const BigInt& other) {
        long long borrow = 0;
        for (size_t i = 0; i < other.digits.size() || borrow; i++) {
            long long sub = (i < other.digits.size() ? other.digits[i] : 0) + borrow;
            if (digits[i] < sub) {
                digits[i] = digits[i] + BASE - sub;
                borrow = 1;
            } else {
                digits[i] -= sub;
                borrow = 0;
            }
        }
        trim();
    }

    void operator+=(long long v) {
        BigInt other(v);
        if (neg == other.neg) {
            add_abs(other);
        } else {
            if (this->abs_less(other)) {
                bool old_neg = neg;
                neg = other.neg;
                // To do (other - this), we need other's magnitude
                BigInt temp = other;
                temp.sub_abs(*this);
                this->digits = temp.digits;
                this->neg = neg;
            } else {
                sub_abs(other);
            }
        }
        trim();
    }

    bool operator<(const BigInt& other) const {
        if (neg != other.neg) return neg;
        if (neg) return !abs_less(other);
        return abs_less(other);
    }

    void print() const {
        if (neg && !(digits.size() == 1 && digits[0] == 0)) cout << "-";
        cout << digits.back();
        for (int i = (int)digits.size() - 2; i >= 0; i--) {
            cout << setfill('0') << setw(9) << digits[i];
        }
        cout << "\n";
    }
};

int main() {
    ios_base::sync_with_stdio(false);
    cin.tie(NULL);

    BigInt total_sum(0);
    BigInt max_prefix(0);
    long long x;

    while (cin >> x) {
        total_sum += x;
        if (max_prefix < total_sum) {
            max_prefix = total_sum;
        }
    }

    total_sum.print();
    max_prefix.print();

    return 0;
}

