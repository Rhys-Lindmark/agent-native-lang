#include <iostream>
#include <string>
#include <vector>
#include <stdexcept>
#include <algorithm>

/**
 * The problem requires arbitrary precision integers ("no overflow").
 * Since the grammar and operations are standard integer arithmetic,
 * we implement a basic BigInt class to handle all calculations.
 */

struct BigInt {
    std::vector<int64_t> digits;
    bool negative;
    static constexpr int64_t BASE = 1e9;

    BigInt(long long v = 0) {
        if (v == 0) negative = false;
        else {
            negative = v < 0;
            unsigned long long abs_v = std::abs(v);
            while (abs_v > 0) {
                digits.push_back(abs_v % BASE);
                abs_v /= BASE;
            }
        }
        trim();
    }

    BigInt(std::string s) {
        negative = false;
        size_t start = 0;
        if (!s.empty() && s[0] == '-') {
            negative = true;
            start = 1;
        }
        for (int i = (int)s.size() - 1; i >= (int)start; i -= 9) {
            int len = 9;
            int pos = std::max((int)start, i - 8);
            digits.push_back(std::stoi(s.substr(pos, i - pos + 1)));
        }
        trim();
    }

    void trim() {
        while (!digits.empty() && digits.back() == 0) digits.pop_back();
        if (digits.empty()) negative = false;
    }

    bool is_zero() const { return digits.empty(); }

    bool operator<(const BigInt& other) const {
        if (negative != other.negative) return negative;
        if (digits.size() != other.digits.size()) 
            return negative ? digits.size() > other.digits.size() : digits.size() < other.digits.size();
        for (int i = (int)digits.size() - 1; i >= 0; i--)
            if (digits[i] != other.digits[i])
                return negative ? digits[i] > other.digits[i] : digits[i] < other.digits[i];
        return false;
    }

    bool operator==(const BigInt& other) const {
        return negative == other.negative && digits == other.digits;
    }

    BigInt operator-() const {
        BigInt res = *this;
        if (!res.is_zero()) res.negative = !res.negative;
        return res;
    }

    BigInt operator+(const BigInt& other) const {
        if (negative == other.negative) {
            BigInt res; res.negative = negative;
            int64_t carry = 0;
            for (size_t i = 0; i < std::max(digits.size(), other.digits.size()) || carry; ++i) {
                int64_t sum = carry + (i < digits.size() ? digits[i] : 0) + (i < other.digits.size() ? other.digits[i] : 0);
                res.digits.push_back(sum % BASE);
                carry = sum / BASE;
            }
            res.trim();
            return res;
        }
        return *this - (-other);
    }

    BigInt operator-(const BigInt& other) const {
        if (negative != other.negative) return *this + (-other);
        if (abs_less(other)) {
            BigInt res = other - *this;
            res.negative = !negative;
            res.trim();
            return res;
        }
        BigInt res; res.negative = negative;
        int64_t borrow = 0;
        for (size_t i = 0; i < digits.size(); ++i) {
            int64_t sub = digits[i] - borrow - (i < other.digits.size() ? other.digits[i] : 0);
            if (sub < 0) { sub += BASE; borrow = 1; } else borrow = 0;
            res.digits.push_back(sub);
        }
        res.trim();
        return res;
    }

    bool abs_less(const BigInt& other) const {
        if (digits.size() != other.digits.size()) return digits.size() < other.digits.size();
        for (int i = (int)digits.size() - 1; i >= 0; i--)
            if (digits[i] != other.digits[i]) return digits[i] < other.digits[i];
        return false;
    }

    BigInt operator*(const BigInt& other) const {
        BigInt res; res.negative = negative != other.negative;
        if (is_zero() || other.is_zero()) return BigInt(0);
        res.digits.assign(digits.size() + other.digits.size(), 0);
        for (size_t i = 0; i < digits.size(); ++i) {
            int64_t carry = 0;
            for (size_t j = 0; j < other.digits.size() || carry; ++j) {
                int64_t cur = res.digits[i + j] + digits[i] * (j < other.digits.size() ? other.digits[j] : 0) + carry;
                res.digits[i + j] = cur % BASE;
                carry = cur / BASE;
            }
        }
        res.trim();
        return res;
    }

    static std::pair<BigInt, BigInt> divmod(BigInt a, BigInt b) {
        if (b.is_zero()) throw std::runtime_error("div0");
        bool res_neg = a.negative != b.negative;
        bool rem_neg = a.negative;
        a.negative = b.negative = false;
        BigInt q, r;
        for (int i = (int)a.digits.size() - 1; i >= 0; i--) {
            r = r * BASE + a.digits[i];
            int64_t low = 0, high = BASE - 1, mid, best = 0;
            while (low <= high) {
                mid = (low + high) / 2;
                if (!(r.abs_less(b * mid))) {
                    best = mid; low = mid + 1;
                } else high = mid - 1;
            }
            q.digits.push_back(best);
            r = r - b * best;
        }
        std::reverse(q.digits.begin(), q.digits.end());
        q.trim(); r.trim();
        q.negative = res_neg; r.negative = rem_neg;
        return {q, r};
    }

    BigInt operator/(const BigInt& other) const { return divmod(*this, other).first; }
    BigInt operator%(const BigInt& other) const { return divmod(*this, other).second; }

    std::string to_string() const {
        if (is_zero()) return "0";
        std::string s = negative ? "-" : "";
        s += std::to_string(digits.back());
        for (int i = (int)digits.size() - 2; i >= 0; i--) {
            std::string t = std::to_string(digits[i]);
            s += std::string(9 - t.size(), '0') + t;
        }
        return s;
    }
};

struct Parser {
    std::string s;
    size_t pos = 0;

    void skip() { while (pos < s.size() && isspace(s[pos])) pos++; }

    bool match(char c) {
        skip();
        if (pos < s.size() && s[pos] == c) { pos++; return true; }
        return false;
    }

    BigInt parse_expr() {
        BigInt res = parse_term();
        while (true) {
            if (match('+')) res = res + parse_term();
            else if (match('-')) res = res - parse_term();
            else break;
        }
        return res;
    }

    BigInt parse_term() {
        BigInt res = parse_unary();
        while (true) {
            if (match('*')) res = res * parse_unary();
            else if (match('/')) {
                BigInt rhs = parse_unary();
                if (rhs.is_zero()) throw std::runtime_error("div0");
                res = res / rhs;
            } else if (match('%')) {
                BigInt rhs = parse_unary();
                if (rhs.is_zero()) throw std::runtime_error("div0");
                res = res % rhs;
            } else break;
        }
        return res;
    }

    BigInt parse_unary() {
        if (match('-')) return -parse_unary();
        return parse_atom();
    }

    BigInt parse_atom() {
        skip();
        if (match('(')) {
            BigInt res = parse_expr();
            if (!match(')')) throw std::runtime_error("parse");
            return res;
        }
        if (pos < s.size() && isdigit(s[pos])) {
            std::string num;
            while (pos < s.size() && isdigit(s[pos])) num += s[pos++];
            return BigInt(num);
        }
        throw std::runtime_error("parse");
    }

    void parse_line() {
        skip();
        if (pos == s.size()) return;
        try {
            BigInt res = parse_expr();
            skip();
            if (pos != s.size()) throw std::runtime_error("parse");
            std::cout << res.to_string() << "\n";
        } catch (const std::runtime_error& e) {
            std::cout << "ERR " << e.what() << "\n";
        }
    }
};

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    std::string line;
    while (std::getline(std::cin, line)) {
        if (line.empty() || std::all_of(line.begin(), line.end(), [](unsigned char c){ return std::isspace(c); })) continue;
        Parser p{line, 0};
        p.parse_line();
    }
    return 0;
}
