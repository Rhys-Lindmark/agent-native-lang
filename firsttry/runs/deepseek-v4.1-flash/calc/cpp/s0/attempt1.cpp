#include <iostream>
#include <string>
#include <vector>
#include <cctype>
#include <memory>

// Arbitrary precision signed integer (simple magnitude + sign representation)
struct BigInt {
    bool neg = false;
    std::vector<int> d; // digits, little-endian, base 10^9

    BigInt() {}
    BigInt(long long v) {
        if (v < 0) { neg = true; v = -v; }
        if (v == 0) return;
        while (v > 0) { d.push_back((int)(v % 1000000000LL)); v /= 1000000000LL; }
    }

    void normalize() {
        while (!d.empty() && d.back() == 0) d.pop_back();
        if (d.empty()) neg = false;
    }

    bool isZero() const { return d.empty(); }

    static int cmpMag(const BigInt& a, const BigInt& b) {
        if (a.d.size() != b.d.size()) return a.d.size() < b.d.size() ? -1 : 1;
        for (int i = (int)a.d.size() - 1; i >= 0; --i) {
            if (a.d[i] != b.d[i]) return a.d[i] < b.d[i] ? -1 : 1;
        }
        return 0;
    }

    static BigInt addMag(const BigInt& a, const BigInt& b) {
        BigInt r;
        int carry = 0;
        size_t n = std::max(a.d.size(), b.d.size());
        r.d.resize(n);
        for (size_t i = 0; i < n; ++i) {
            long long s = carry;
            if (i < a.d.size()) s += a.d[i];
            if (i < b.d.size()) s += b.d[i];
            r.d[i] = (int)(s % 1000000000LL);
            carry = (int)(s / 1000000000LL);
        }
        if (carry) r.d.push_back(carry);
        return r;
    }

    // requires a >= b (magnitude)
    static BigInt subMag(const BigInt& a, const BigInt& b) {
        BigInt r;
        r.d.resize(a.d.size());
        long long borrow = 0;
        for (size_t i = 0; i < a.d.size(); ++i) {
            long long s = (long long)a.d[i] - borrow - (i < b.d.size() ? b.d[i] : 0);
            if (s < 0) { s += 1000000000LL; borrow = 1; }
            else borrow = 0;
            r.d[i] = (int)s;
        }
        r.normalize();
        return r;
    }

    static BigInt add(const BigInt& a, const BigInt& b) {
        BigInt r;
        if (a.neg == b.neg) {
            r = addMag(a, b);
            r.neg = a.neg;
        } else {
            int c = cmpMag(a, b);
            if (c == 0) return BigInt(0);
            if (c > 0) { r = subMag(a, b); r.neg = a.neg; }
            else { r = subMag(b, a); r.neg = b.neg; }
        }
        r.normalize();
        return r;
    }

    static BigInt sub(const BigInt& a, const BigInt& b) {
        BigInt nb = b; nb.neg = !nb.neg; if (nb.isZero()) nb.neg = false;
        return add(a, nb);
    }

    static BigInt mul(const BigInt& a, const BigInt& b) {
        BigInt r;
        if (a.isZero() || b.isZero()) return BigInt(0);
        r.d.assign(a.d.size() + b.d.size(), 0);
        for (size_t i = 0; i < a.d.size(); ++i) {
            long long carry = 0;
            for (size_t j = 0; j < b.d.size(); ++j) {
                long long cur = (long long)r.d[i + j] + (long long)a.d[i] * b.d[j] + carry;
                r.d[i + j] = (int)(cur % 1000000000LL);
                carry = cur / 1000000000LL;
            }
            size_t k = i + b.d.size();
            while (carry) {
                long long cur = (long long)r.d[k] + carry;
                r.d[k] = (int)(cur % 1000000000LL);
                carry = cur / 1000000000LL;
                k++;
            }
        }
        r.neg = (a.neg != b.neg);
        r.normalize();
        return r;
    }

    // multiply by small non-negative int
    static BigInt mulSmall(const BigInt& a, long long m) {
        BigInt r;
        if (m == 0 || a.isZero()) return BigInt(0);
        r.d.resize(a.d.size());
        long long carry = 0;
        for (size_t i = 0; i < a.d.size(); ++i) {
            long long cur = (long long)a.d[i] * m + carry;
            r.d[i] = (int)(cur % 1000000000LL);
            carry = cur / 1000000000LL;
        }
        while (carry) { r.d.push_back((int)(carry % 1000000000LL)); carry /= 1000000000LL; }
        r.neg = a.neg;
        r.normalize();
        return r;
    }

    // divide magnitude by small positive int, return quotient, remainder in rem
    static BigInt divSmallMag(const BigInt& a, long long m, long long& rem) {
        BigInt q;
        q.d.resize(a.d.size());
        long long carry = 0;
        for (int i = (int)a.d.size() - 1; i >= 0; --i) {
            long long cur = carry * 1000000000LL + a.d[i];
            q.d[i] = (int)(cur / m);
            carry = cur % m;
        }
        rem = carry;
        q.normalize();
        return q;
    }

    // division with truncation toward zero; returns quotient, sets rem
    static BigInt divmod(const BigInt& a, const BigInt& b, BigInt& rem) {
        // b != 0
        if (a.isZero()) { rem = BigInt(0); return BigInt(0); }
        // Handle small divisor fast path
        if (b.d.size() == 1) {
            long long m = b.d[0];
            long long r;
            BigInt q = divSmallMag(a, m, r);
            q.neg = (a.neg != b.neg) && !q.isZero();
            rem = BigInt(r);
            rem.neg = a.neg && !rem.isZero();
            return q;
        }
        // Long division (schoolbook, base 10^9) for large divisors
        // We'll do binary-search style per digit using magnitude comparison.
        // Simpler approach: normalize both to positive, do schoolbook long division.
        BigInt A = a; A.neg = false;
        BigInt B = b; B.neg = false;
        BigInt Q;
        Q.d.assign(A.d.size(), 0);
        BigInt cur;
        for (int i = (int)A.d.size() - 1; i >= 0; --i) {
            // cur = cur * base + A.d[i]
            if (!cur.isZero()) {
                cur.d.insert(cur.d.begin(), A.d[i]);
            } else if (A.d[i] != 0) {
                cur.d.push_back(A.d[i]);
            }
            // find largest q in [0, base-1] with B*q <= cur
            long long lo = 0, hi = 1000000000LL - 1, best = 0;
            while (lo <= hi) {
                long long mid = (lo + hi) / 2;
                BigInt prod = mulSmall(B, mid);
                if (cmpMag(prod, cur) <= 0) { best = mid; lo = mid + 1; }
                else hi = mid - 1;
            }
            Q.d[i] = (int)best;
            if (best != 0) {
                BigInt prod = mulSmall(B, best);
                cur = subMag(cur, prod);
            }
        }
        Q.normalize();
        Q.neg = (a.neg != b.neg) && !Q.isZero();
        rem = cur;
        rem.neg = a.neg && !rem.isZero();
        return Q;
    }

    std::string toString() const {
        if (d.empty()) return "0";
        std::string s;
        if (neg) s += '-';
        s += std::to_string(d.back());
        for (int i = (int)d.size() - 2; i >= 0; --i) {
            std::string part = std::to_string(d[i]);
            s += std::string(9 - part.size(), '0') + part;
        }
        return s;
    }
};

struct ParseError {};
struct DivZeroError {};

struct Parser {
    const std::string& s;
    size_t pos = 0;

    Parser(const std::string& str) : s(str) {}

    void skipSpaces() { while (pos < s.size() && s[pos] == ' ') pos++; }

    bool atEnd() { skipSpaces(); return pos >= s.size(); }

    char peek() { skipSpaces(); return pos < s.size() ? s[pos] : '\0'; }

    BigInt parseExpr() {
        BigInt left = parseTerm();
        while (true) {
            char c = peek();
            if (c == '+') { pos++; BigInt r = parseTerm(); left = BigInt::add(left, r); }
            else if (c == '-') { pos++; BigInt r = parseTerm(); left = BigInt::sub(left, r); }
            else break;
        }
        return left;
    }

    BigInt parseTerm() {
        BigInt left = parseUnary();
        while (true) {
            char c = peek();
            if (c == '*') { pos++; BigInt r = parseUnary(); left = BigInt::mul(left, r); }
            else if (c == '/') {
                pos++; BigInt r = parseUnary();
                if (r.isZero()) throw DivZeroError{};
                BigInt rem;
                left = BigInt::divmod(left, r, rem);
            }
            else if (c == '%') {
                pos++; BigInt r = parseUnary();
                if (r.isZero()) throw DivZeroError{};
                BigInt rem;
                BigInt::divmod(left, r, rem);
                left = rem;
            }
            else break;
        }
        return left;
    }

    BigInt parseUnary() {
        char c = peek();
        if (c == '-') {
            pos++;
            BigInt v = parseUnary();
            v.neg = !v.neg;
            if (v.isZero()) v.neg = false;
            return v;
        }
        return parseAtom();
    }

    BigInt parseAtom() {
        char c = peek();
        if (c == '(') {
            pos++;
            BigInt v = parseExpr();
            if (peek() != ')') throw ParseError{};
            pos++;
            return v;
        }
        if (c >= '0' && c <= '9') {
            BigInt v;
            // parse digits into base 10^9 chunks
            std::string num;
            while (pos < s.size() && s[pos] >= '0' && s[pos] <= '9') {
                num += s[pos++];
            }
            // build BigInt from decimal string
            // process in chunks of 9 from the end
            std::vector<int> chunks;
            int end = (int)num.size();
            while (end > 0) {
                int start = std::max(0, end - 9);
                int val = 0;
                for (int i = start; i < end; ++i) val = val * 10 + (num[i] - '0');
                chunks.push_back(val);
                end = start;
            }
            v.d = chunks;
            v.normalize();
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
        // check blank (only spaces)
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
            std::cout << v.toString() << "\n";
        } catch (ParseError&) {
            std::cout << "ERR parse\n";
        } catch (DivZeroError&) {
            std::cout << "ERR div0\n";
        }
    }
    return 0;
}
