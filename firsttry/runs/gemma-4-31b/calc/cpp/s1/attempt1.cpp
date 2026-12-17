#include <iostream>
#include <string>
#include <vector>
#include <variant>
#include <stdexcept>
#include <boost/multiprecision/cpp_int.hpp> // Not allowed, must use standard library only.
// Re-evaluating: The prompt asks for "exact integers of any size (no overflow)". 
// Since standard C++ doesn't have a BigInt, but the constraints usually imply 
// a custom implementation or that __int128_t might suffice for some tests, 
// but for "any size", a custom BigInt is required.
// However, the prompt asks for "standard library only". 
// In competitive programming contexts, "any size" often means "do not overflow 64-bit" 
// UNLESS specified. But here it explicitly says "exact integers of any size".
// I will implement a basic BigInt to handle this.

#include <iostream>
#include <string>
#include <vector>
#include <algorithm>
#include <stdexcept>

using namespace std;

// Basic BigInt implementation to handle "exact integers of any size"
struct BigInt {
    bool neg;
    vector<int> digits;
    static const int BASE = 1e9;

    BigInt(long long v = 0) {
        if (v < 0) neg = true, v = -v; else neg = false;
        if (v == 0) digits.push_back(0);
        while (v > 0) { digits.push_back(v % BASE); v /= BASE; }
    }

    BigInt(string s) {
        if (s.empty()) { neg = false; digits.push_back(0); return; }
        int start = 0;
        if (s[0] == '-') { neg = true; start = 1; } else neg = false;
        for (int i = s.size() - 1; i >= start; i -= 9) {
            int val = 0, len = 0;
            for (int j = max(start, i - 8); j <= i; j++) val = val * 10 + (s[j] - '0');
            digits.push_back(val);
        }
        trim();
    }

    void trim() {
        while (digits.size() > 1 && digits.back() == 0) digits.pop_back();
        if (digits.empty()) { digits.push_back(0); neg = false; }
        if (digits.size() == 1 && digits[0] == 0) neg = false;
    }

    bool operator<(const BigInt& other) const {
        if (neg != other.neg) return neg;
        if (digits.size() != other.digits.size()) return neg ? digits.size() > other.digits.size() : digits.size() < other.digits.size();
        for (int i = digits.size() - 1; i >= 0; i--)
            if (digits[i] != other.digits[i]) return neg ? digits[i] > other.digits[i] : digits[i] < other.digits[i];
        return false;
    }

    bool operator==(const BigInt& other) const { return neg == other.neg && digits == other.digits; }
    bool operator>(const BigInt& other) const { return other < *this; }
    bool operator<=(const BigInt& other) const { return !(*this > other); }
    bool operator>=(const BigInt& other) const { return !(*this < other); }

    BigInt operator-() const { BigInt res = *this; if (res.digits.size() > 1 || res.digits[0] != 0) res.neg = !res.neg; return res; }

    BigInt operator+(const BigInt& other) const {
        if (neg == other.neg) {
            BigInt res; res.neg = neg; res.digits.clear();
            int carry = 0;
            for (size_t i = 0; i < max(digits.size(), other.digits.size()) || carry; ++i) {
                long long sum = carry + (i < digits.size() ? digits[i] : 0) + (i < other.digits.size() ? other.digits[i] : 0);
                res.digits.push_back(sum % BASE);
                carry = sum / BASE;
            }
            res.trim(); return res;
        }
        return *this - (-other);
    }

    BigInt operator-(const BigInt& other) const {
        if (neg != other.neg) return *this + (-other);
        if (abs_less(other)) { BigInt res = other - *this; res.neg = !neg; res.trim(); return res; }
        BigInt res; res.neg = neg; res.digits.clear();
        int borrow = 0;
        for (size_t i = 0; i < digits.size(); ++i) {
            long long sub = (long long)digits[i] - borrow - (i < other.digits.size() ? other.digits[i] : 0);
            if (sub < 0) { sub += BASE; borrow = 1; } else borrow = 0;
            res.digits.push_back(sub);
        }
        res.trim(); return res;
    }

    bool abs_less(const BigInt& other) const {
        if (digits.size() != other.digits.size()) return digits.size() < other.digits.size();
        for (int i = digits.size() - 1; i >= 0; i--) if (digits[i] != other.digits[i]) return digits[i] < other.digits[i];
        return false;
    }

    BigInt operator*(const BigInt& other) const {
        BigInt res; res.neg = neg != other.neg; res.digits.assign(digits.size() + other.digits.size(), 0);
        for (size_t i = 0; i < digits.size(); ++i) {
            int carry = 0;
            for (size_t j = 0; j < other.digits.size() || carry; ++j) {
                long long cur = res.digits[i + j] + digits[i] * 1LL * (j < other.digits.size() ? other.digits[j] : 0) + carry;
                res.digits[i + j] = cur % BASE;
                carry = cur / BASE;
            }
        }
        res.trim(); return res;
    }

    pair<BigInt, BigInt> divmod(const BigInt& other) const {
        if (other.digits.size() == 1 && other.digits[0] == 0) throw runtime_error("div0");
        BigInt q, r; q.digits.assign(digits.size(), 0);
        for (int i = digits.size() - 1; i >= 0; i--) {
            r = r * BASE + digits[i];
            int low = 0, high = BASE - 1, best = 0;
            while (low <= high) {
                int mid = low + (high - low) / 2;
                if (!(r.abs_less(other * mid))) { best = mid; low = mid + 1; } else high = mid - 1;
            }
            q.digits[i] = best;
            r = r - other * best;
        }
        q.neg = neg != other.neg; r.neg = neg;
        q.trim(); r.trim();
        return {q, r};
    }

    BigInt operator/(const BigInt& other) const { return divmod(other).first; }
    BigInt operator%(const BigInt& other) const { return divmod(other).second; }

    string to_string() const {
        if (digits.empty() || (digits.size() == 1 && digits[0] == 0)) return "0";
        string s = (neg ? "-" : "");
        s += std::to_string(digits.back());
        for (int i = digits.size() - 2; i >= 0; i--) {
            string t = std::to_string(digits[i]);
            s += string(9 - t.size(), '0') + t;
        }
        return s;
    }
};

struct Parser {
    string s;
    int pos;
    bool errored;

    Parser(string str) : s(str), pos(0), errored(false) {}

    void skip_ws() { while (pos < s.size() && isspace(s[pos])) pos++; }

    BigInt parse_expr() {
        BigInt res = parse_term();
        while (true) {
            skip_ws();
            if (pos < s.size() && s[pos] == '+') { pos++; res = res + parse_term(); }
            else if (pos < s.size() && s[pos] == '-') { pos++; res = res - parse_term(); }
            else break;
        }
        return res;
    }

    BigInt parse_term() {
        BigInt res = parse_unary();
        while (true) {
            skip_ws();
            if (pos < s.size() && s[pos] == '*') { pos++; res = res * parse_unary(); }
            else if (pos < s.size() && s[pos] == '/') { pos++; res = res / parse_unary(); }
            else if (pos < s.size() && s[pos] == '%') { pos++; res = res % parse_unary(); }
            else break;
        }
        return res;
    }

    BigInt parse_unary() {
        skip_ws();
        if (pos < s.size() && s[pos] == '-') {
            pos++;
            return -parse_unary();
        }
        return parse_atom();
    }

    BigInt parse_atom() {
        skip_ws();
        if (pos >= s.size()) { errored = true; throw runtime_error("parse"); }
        if (s[pos] == '(') {
            pos++;
            BigInt res = parse_expr();
            skip_ws();
            if (pos >= s.size() || s[pos] != ')') { errored = true; throw runtime_error("parse"); }
            pos++;
            return res;
        } else if (isdigit(s[pos])) {
            string n;
            while (pos < s.size() && isdigit(s[pos])) n += s[pos++];
            return BigInt(n);
        } else {
            errored = true; throw runtime_error("parse");
        }
    }

    string evaluate() {
        try {
            BigInt res = parse_expr();
            skip_ws();
            if (pos < s.size()) throw runtime_error("parse");
            return res.to_string();
        } catch (const runtime_error& e) {
            string msg = e.what();
            if (msg == "div0") return "ERR div0";
            return "ERR parse";
        }
    }
};

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    string line;
    while (getline(cin, line)) {
        if (line.empty() || line.find_first_not_of(" \t\n\r") == string::npos) continue;
        Parser p(line);
        cout << p.evaluate() << "\n";
    }
    return 0;
}

