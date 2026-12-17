#include <iostream>
#include <string>
#include <vector>
#include <algorithm>
#include <stdexcept>

using namespace std;

// Custom BigInt implementation to handle "exact integers of any size"
// since standard C++ does not provide a BigInt class.
struct BigInt {
    bool neg;
    vector<int> digits;
    static const int BASE = 1000000000;

    BigInt(long long v = 0) {
        if (v < 0) neg = true, v = -v; else neg = false;
        if (v == 0) digits.push_back(0);
        while (v > 0) { digits.push_back(v % BASE); v /= BASE; }
    }

    BigInt(string s) {
        if (s.empty()) { neg = false; digits.push_back(0); return; }
        int start = 0;
        if (s[0] == '-') { neg = true; start = 1; } else neg = false;
        for (int i = (int)s.size() - 1; i >= start; i -= 9) {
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

    bool abs_less(const BigInt& other) const {
        if (digits.size() != other.digits.size()) return digits.size() < other.digits.size();
        for (int i = (int)digits.size() - 1; i >= 0; i--) 
            if (digits[i] != other.digits[i]) return digits[i] < other.digits[i];
        return false;
    }

    bool operator<(const BigInt& other) const {
        if (neg != other.neg) return neg;
        if (neg) return other.abs_less(*this);
        return abs_less(other);
    }

    bool operator==(const BigInt& other) const { return neg == other.neg && digits == other.digits; }

    BigInt operator-() const { 
        if (digits.size() == 1 && digits[0] == 0) return *this;
        BigInt res = *this; res.neg = !res.neg; return res; 
    }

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
        for (int i = (int)digits.size() - 1; i >= 0; i--) {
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
        for (int i = (int)digits.size() - 2; i >= 0; i--) {
            string t = std::to_string(digits[i]);
            s += string(9 - t.size(), '0') + t;
        }
        return s;
    }
};

struct Parser {
    string s;
    int pos;

    Parser(string str) : s(str), pos(0) {}

    void skip_ws() { while (pos < (int)s.size() && isspace(s[pos])) pos++; }

    BigInt parse_expr() {
        BigInt res = parse_term();
        while (true) {
            skip_ws();
            if (pos < (int)s.size() && s[pos] == '+') { pos++; res = res + parse_term(); }
            else if (pos < (int)s.size() && s[pos] == '-') { pos++; res = res - parse_term(); }
            else break;
        }
        return res;
    }

    BigInt parse_term() {
        BigInt res = parse_unary();
        while (true) {
            skip_ws();
            if (pos < (int)s.size() && s[pos] == '*') { pos++; res = res * parse_unary(); }
            else if (pos < (int)s.size() && s[pos] == '/') { pos++; res = res / parse_unary(); }
            else if (pos < (int)s.size() && s[pos] == '%') { pos++; res = res % parse_unary(); }
            else break;
        }
        return res;
    }

    BigInt parse_unary() {
        skip_ws();
        if (pos < (int)s.size() && s[pos] == '-') {
            pos++;
            return -parse_unary();
        }
        return parse_atom();
    }

    BigInt parse_atom() {
        skip_ws();
        if (pos >= (int)s.size()) throw runtime_error("parse");
        if (s[pos] == '(') {
            pos++;
            BigInt res = parse_expr();
            skip_ws();
            if (pos >= (int)s.size() || s[pos] != ')') throw runtime_error("parse");
            pos++;
            return res;
        } else if (isdigit(s[pos])) {
            string n;
            while (pos < (int)s.size() && isdigit(s[pos])) n += s[pos++];
            return BigInt(n);
        } else {
            throw runtime_error("parse");
        }
    }

    string evaluate() {
        try {
            BigInt res = parse_expr();
            skip_ws();
            if (pos < (int)s.size()) throw runtime_error("parse");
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
        bool has_content = false;
        for (char c : line) if (!isspace(c)) { has_content = true; break; }
        if (!has_content) continue;
        Parser p(line);
        cout << p.evaluate() << "\n";
    }
    return 0;
}
