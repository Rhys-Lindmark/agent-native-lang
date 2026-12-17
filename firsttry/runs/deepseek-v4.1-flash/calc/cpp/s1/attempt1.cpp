#include <iostream>
#include <string>
#include <vector>
#include <cctype>
#include <stdexcept>
#include <algorithm>

// Arbitrary precision signed integer, base 10^9 limbs.
struct BigInt {
    static constexpr long long BASE = 1000000000LL;
    std::vector<long long> d; // little-endian, each in [0, BASE)
    bool neg = false;

    BigInt() {}
    BigInt(long long v) {
        if (v < 0) { neg = true; v = -v; }
        if (v == 0) return;
        while (v > 0) { d.push_back(v % BASE); v /= BASE; }
    }

    void trim() {
        while (!d.empty() && d.back() == 0) d.pop_back();
        if (d.empty()) neg = false;
    }

    bool isZero() const { return d.empty(); }

    static int cmpAbs(const BigInt& a, const BigInt& b) {
        if (a.d.size() != b.d.size()) return a.d.size() < b.d.size() ? -1 : 1;
        for (int i = (int)a.d.size() - 1; i >= 0; --i) {
            if (a.d[i] != b.d[i]) return a.d[i] < b.d[i] ? -1 : 1;
        }
        return 0;
    }

    static BigInt addAbs(const BigInt& a, const BigInt& b) {
        BigInt r;
        long long carry = 0;
        size_t n = std::max(a.d.size(), b.d.size());
        r.d.resize(n);
        for (size_t i = 0; i < n; ++i) {
            long long s = carry;
            if (i < a.d.size()) s += a.d[i];
            if (i < b.d.size()) s += b.d[i];
            r.d[i] = s % BASE;
            carry = s / BASE;
        }
        if (carry) r.d.push_back(carry);
        return r;
    }

    // requires |a| >= |b|
    static BigInt subAbs(const BigInt& a, const BigInt& b) {
        BigInt r;
        r.d.resize(a.d.size());
        long long borrow = 0;
        for (size_t i = 0; i < a.d.size(); ++i) {
            long long s = a.d[i] - borrow;
            if (i < b.d.size()) s -= b.d[i];
            if (s < 0) { s += BASE; borrow = 1; } else borrow = 0;
            r.d[i] = s;
        }
        r.trim();
        return r;
    }

    static BigInt mulAbs(const BigInt& a, const BigInt& b) {
        if (a.isZero() || b.isZero()) return BigInt(0);
        BigInt r;
        r.d.assign(a.d.size() + b.d.size(), 0);
        for (size_t i = 0; i < a.d.size(); ++i) {
            long long carry = 0;
            for (size_t j = 0; j < b.d.size(); ++j) {
                long long cur = r.d[i + j] + a.d[i] * b.d[j] + carry;
                r.d[i + j] = cur % BASE;
                carry = cur / BASE;
            }
            size_t k = i + b.d.size();
            while (carry) {
                long long cur = r.d[k] + carry;
                r.d[k] = cur % BASE;
                carry = cur / BASE;
                ++k;
            }
        }
        r.trim();
        return r;
    }

    // division of abs by abs, returns quotient and remainder
    static void divModAbs(const BigInt& a, const BigInt& b, BigInt& q, BigInt& r) {
        // b nonzero
        if (cmpAbs(a, b) < 0) { q = BigInt(0); r = a; return; }
        q.d.assign(a.d.size(), 0);
        r = BigInt(0);
        for (int i = (int)a.d.size() - 1; i >= 0; --i) {
            // r = r * BASE + a.d[i]
            if (!r.isZero()) {
                r.d.insert(r.d.begin(), a.d[i]);
            } else {
                if (a.d[i] != 0) r.d.push_back(a.d[i]);
            }
            r.trim();
            // find digit
            long long lo = 0, hi = BASE - 1, best = 0;
            while (lo <= hi) {
                long long mid = (lo + hi) / 2;
                BigInt t = mulAbs(b, BigInt(mid));
                if (cmpAbs(t, r) <= 0) { best = mid; lo = mid + 1; }
                else hi = mid - 1;
            }
            q.d[i] = best;
            if (best) {
                BigInt t = mulAbs(b, BigInt(best));
                r = subAbs(r, t);
            }
        }
        q.trim();
        r.trim();
    }

    BigInt operator+(const BigInt& o) const {
        BigInt r;
        if (neg == o.neg) {
            r = addAbs(*this, o);
            r.neg = neg;
        } else {
            int c = cmpAbs(*this, o);
            if (c == 0) return BigInt(0);
            if (c > 0) { r = subAbs(*this, o); r.neg = neg; }
            else { r = subAbs(o, *this); r.neg = o.neg; }
        }
        r.trim();
        return r;
    }

    BigInt operator-(const BigInt& o) const {
        BigInt t = o; t.neg = !t.neg;
        if (t.isZero()) t.neg = false;
        return *this + t;
    }

    BigInt operator*(const BigInt& o) const {
        BigInt r = mulAbs(*this, o);
        r.neg = (neg != o.neg) && !r.isZero();
        return r;
    }

    // truncating division
    BigInt operator/(const BigInt& o) const {
        BigInt q, r;
        divModAbs(*this, o, q, r);
        q.neg = (neg != o.neg) && !q.isZero();
        return q;
    }

    // remainder with sign of left operand
    BigInt operator%(const BigInt& o) const {
        BigInt q, r;
        divModAbs(*this, o, q, r);
        r.neg = neg && !r.isZero();
        return r;
    }

    std::string toString() const {
        if (isZero()) return "0";
        std::string s;
        if (neg) s += '-';
        s += std::to_string(d.back());
        for (int i = (int)d.size() - 2; i >= 0; --i) {
            std::string t = std::to_string(d[i]);
            s += std::string(9 - t.size(), '0') + t;
        }
        return s;
    }
};

struct ParseError {};
struct DivZero {};

struct Parser {
    const std::string& s;
    size_t pos = 0;

    Parser(const std::string& str) : s(str) {}

    void skipSpaces() {
        while (pos < s.size() && s[pos] == ' ') ++pos;
    }

    bool atEnd() {
        skipSpaces();
        return pos >= s.size();
    }

    char peek() {
        skipSpaces();
        if (pos >= s.size()) return 0;
        return s[pos];
    }

    BigInt parseExpr() {
        BigInt v = parseTerm();
        while (true) {
            char c = peek();
            if (c == '+') { ++pos; BigInt r = parseTerm(); v = v + r; }
            else if (c == '-') { ++pos; BigInt r = parseTerm(); v = v - r; }
            else break;
        }
        return v;
    }

    BigInt parseTerm() {
        BigInt v = parseUnary();
        while (true) {
            char c = peek();
            if (c == '*') { ++pos; BigInt r = parseUnary(); v = v * r; }
            else if (c == '/') {
                ++pos; BigInt r = parseUnary();
                if (r.isZero()) throw DivZero{};
                v = v / r;
            }
            else if (c == '%') {
                ++pos; BigInt r = parseUnary();
                if (r.isZero()) throw DivZero{};
                v = v % r;
            }
            else break;
        }
        return v;
    }

    BigInt parseUnary() {
        char c = peek();
        if (c == '-') {
            ++pos;
            BigInt v = parseUnary();
            v.neg = !v.neg;
            if (v.isZero()) v.neg = false;
            return v;
        }
        return parseAtom();
    }

    BigInt parseAtom() {
        skipSpaces();
        if (pos >= s.size()) throw ParseError{};
        char c = s[pos];
        if (c == '(') {
            ++pos;
            BigInt v = parseExpr();
            skipSpaces();
            if (pos >= s.size() || s[pos] != ')') throw ParseError{};
            ++pos;
            return v;
        }
        if (c >= '0' && c <= '9') {
            BigInt v(0);
            while (pos < s.size() && s[pos] >= '0' && s[pos] <= '9') {
                v = v * BigInt(10) + BigInt(s[pos] - '0');
                ++pos;
            }
            return v;
        }
        throw ParseError{};
    }
};

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    std::string line;
    while (std::getline(std::cin, line)) {
        // ignore blank lines (only spaces)
        bool blank = true;
        for (char c : line) if (c != ' ' && c != '\t' && c != '\r') { blank = false; break; }
        if (blank) continue;

        Parser p(line);
        try {
            BigInt v = p.parseExpr();
            if (!p.atEnd()) {
                std::cout << "ERR parse\n";
                continue;
            }
            std::cout << v.toString() << '\n';
        } catch (const ParseError&) {
            std::cout << "ERR parse\n";
        } catch (const DivZero&) {
            std::cout << "ERR div0\n";
        }
    }
    return 0;
}
