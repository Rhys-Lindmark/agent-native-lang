#include <iostream>
#include <string>
#include <vector>
#include <cctype>
#include <algorithm>
#include <stdexcept>

// Big integer class for exact arithmetic with arbitrary size
struct BigInt {
    std::vector<int> digits; // little-endian, base 10^9
    bool negative;
    
    static const int BASE = 1000000000;
    static const int BASE_DIGITS = 9;
    
    BigInt() : digits(1, 0), negative(false) {}
    
    BigInt(long long val) : negative(val < 0) {
        if (val == 0) {
            digits.push_back(0);
            return;
        }
        unsigned long long abs_val = (unsigned long long)(negative ? -val : val);
        while (abs_val > 0) {
            digits.push_back(abs_val % BASE);
            abs_val /= BASE;
        }
    }
    
    BigInt(const std::string& s) : negative(false) {
        parse(s);
    }
    
    void parse(const std::string& s) {
        digits.clear();
        negative = false;
        size_t i = 0;
        if (s.empty()) {
            digits.push_back(0);
            return;
        }
        if (s[0] == '-') {
            negative = true;
            i = 1;
        } else if (s[0] == '+') {
            i = 1;
        }
        
        // Skip leading zeros
        while (i < s.size() && s[i] == '0') i++;
        
        if (i >= s.size()) {
            digits.push_back(0);
            negative = false;
            return;
        }
        
        // Process in chunks of BASE_DIGITS from the right
        int len = s.size() - i;
        int start = i + len;
        for (int pos = start; pos > i; ) {
            int chunk_len = std::min(BASE_DIGITS, pos - i);
            int d = 0;
            for (int j = 0; j < chunk_len; j++) {
                d = d * 10 + (s[pos - chunk_len + j] - '0');
            }
            digits.push_back(d);
            pos -= chunk_len;
        }
        
        trim();
    }
    
    void trim() {
        while (digits.size() > 1 && digits.back() == 0) {
            digits.pop_back();
        }
        if (digits.size() == 1 && digits[0] == 0) {
            negative = false;
        }
    }
    
    bool isZero() const {
        return digits.size() == 1 && digits[0] == 0;
    }
    
    // Compare absolute values
    int cmpAbs(const BigInt& other) const {
        if (digits.size() != other.digits.size()) {
            return digits.size() > other.digits.size() ? 1 : -1;
        }
        for (int i = digits.size() - 1; i >= 0; i--) {
            if (digits[i] != other.digits[i]) {
                return digits[i] > other.digits[i] ? 1 : -1;
            }
        }
        return 0;
    }
    
    int compare(const BigInt& other) const {
        if (negative != other.negative) {
            return negative ? -1 : 1;
        }
        int c = cmpAbs(other);
        return negative ? -c : c;
    }
    
    // Add two non-negative BigInts
    static BigInt addNonNeg(const BigInt& a, const BigInt& b) {
        BigInt res;
        res.digits.clear();
        res.negative = false;
        int carry = 0;
        size_t n = std::max(a.digits.size(), b.digits.size());
        for (size_t i = 0; i < n || carry; i++) {
            int da = (i < a.digits.size()) ? a.digits[i] : 0;
            int db = (i < b.digits.size()) ? b.digits[i] : 0;
            int sum = da + db + carry;
            carry = sum / BASE;
            res.digits.push_back(sum % BASE);
        }
        res.trim();
        return res;
    }
    
    // Subtract b from a where |a| >= |b|, both non-negative
    static BigInt subNonNeg(const BigInt& a, const BigInt& b) {
        BigInt res;
        res.digits.clear();
        res.negative = false;
        int borrow = 0;
        for (size_t i = 0; i < a.digits.size(); i++) {
            int da = a.digits[i];
            int db = (i < b.digits.size()) ? b.digits[i] : 0;
            int diff = da - db - borrow;
            if (diff < 0) {
                diff += BASE;
                borrow = 1;
            } else {
                borrow = 0;
            }
            res.digits.push_back(diff);
        }
        res.trim();
        return res;
    }
    
    BigInt operator+(const BigInt& other) const {
        if (negative == other.negative) {
            BigInt res = addNonNeg(*this, other);
            res.negative = negative;
            if (res.isZero()) res.negative = false;
            return res;
        }
        int c = cmpAbs(other);
        if (c == 0) return BigInt(0);
        if (c > 0) {
            BigInt res = subNonNeg(*this, other);
            res.negative = negative;
            if (res.isZero()) res.negative = false;
            return res;
        } else {
            BigInt res = subNonNeg(other, *this);
            res.negative = other.negative;
            if (res.isZero()) res.negative = false;
            return res;
        }
    }
    
    BigInt operator-(const BigInt& other) const {
        BigInt neg_other = other;
        neg_other.negative = !neg_other.negative;
        if (neg_other.isZero()) neg_other.negative = false;
        return *this + neg_other;
    }
    
    BigInt operator-() const {
        BigInt res = *this;
        if (!res.isZero()) res.negative = !res.negative;
        return res;
    }
    
    // Multiply two non-negative BigInts
    static BigInt mulNonNeg(const BigInt& a, const BigInt& b) {
        if (a.isZero() || b.isZero()) return BigInt(0);
        BigInt res;
        res.digits.assign(a.digits.size() + b.digits.size(), 0);
        res.negative = false;
        for (size_t i = 0; i < a.digits.size(); i++) {
            if (a.digits[i] == 0) continue;
            long long carry = 0;
            for (size_t j = 0; j < b.digits.size() || carry; j++) {
                long long cur = res.digits[i + j] + carry;
                if (j < b.digits.size()) {
                    cur += (long long)a.digits[i] * b.digits[j];
                }
                carry = cur / BASE;
                res.digits[i + j] = cur % BASE;
            }
        }
        res.trim();
        return res;
    }
    
    BigInt operator*(const BigInt& other) const {
        BigInt res = mulNonNeg(*this, other);
        res.negative = (negative != other.negative);
        if (res.isZero()) res.negative = false;
        return res;
    }
    
    // Divide by a single digit (non-zero), returns quotient and remainder
    static BigInt divByDigit(const BigInt& a, int d, int& rem) {
        BigInt q;
        q.digits.resize(a.digits.size());
        q.negative = false;
        long long r = 0;
        for (int i = a.digits.size() - 1; i >= 0; i--) {
            r = r * BASE + a.digits[i];
            q.digits[i] = r / d;
            r %= d;
        }
        q.trim();
        rem = r;
        return q;
    }
    
    // Long division: a / b, both non-negative, b != 0
    static BigInt divNonNeg(const BigInt& a, const BigInt& b) {
        if (b.isZero()) throw std::runtime_error("div0");
        if (a.cmpAbs(b) < 0) return BigInt(0);
        
        BigInt q;
        q.digits.assign(a.digits.size(), 0);
        q.negative = false;
        
        // Simple schoolbook division isn't trivial. Let's use a different approach.
        // We'll do binary search or repeated subtraction? No, that's too slow for big numbers.
        // Let's implement proper long division.
        
        // Actually, let me use a simpler approach: convert to string-based division is complex.
        // For competitive programming style, we can use boost but we can't.
        // Let me implement a working long division.
        
        // Alternative: use the fact that we can estimate each digit of quotient.
        // This is getting complex. Let me try a different strategy.
        
        // For simplicity and correctness, let me implement division using repeated 
        // doubling of divisor until it exceeds dividend, then subtract.
        // This is O(log(n)^2) which might be acceptable for reasonable inputs.
        
        if (a.isZero()) return BigInt(0);
        
        BigInt result;
        result.digits.clear();
        result.negative = false;
        
        // We need to compute a / b properly.
        // Let me try converting to decimal string and doing manual division.
        // That's also complex.
        
        // Let me use a known algorithm: Knuth's Algorithm D adapted for base 10^9.
        // For now, let me use a simpler but potentially slower method that works correctly.
        
        // Estimate number of digits in quotient
        // Use logarithmic estimation or just do it digit by digit from most significant
        
        // Actually, let me just implement it carefully:
        BigInt remainder = a;
        std::vector<BigInt> powers;
        std::vector<BigInt> quotients;
        
        BigInt current_b = b;
        BigInt current_q(1);
        
        while (current_b.cmpAbs(remainder) <= 0) {
            powers.push_back(current_b);
            quotients.push_back(current_q);
            current_b = current_b + current_b;
            current_q = current_q + current_q;
        }
        
        for (int i = powers.size() - 1; i >= 0; i--) {
            if (remainder.compare(powers[i]) >= 0) {
                remainder = remainder - powers[i];
                result = result + quotients[i];
            }
        }
        
        return result;
    }
    
    BigInt operator/(const BigInt& other) const {
        if (other.isZero()) throw std::runtime_error("div0");
        if (isZero()) return BigInt(0);
        
        BigInt q = divNonNeg(*this, other);
        q.negative = (negative != other.negative);
        if (q.isZero()) q.negative = false;
        return q;
    }
    
    BigInt operator%(const BigInt& other) const {
        if (other.isZero()) throw std::runtime_error("div0");
        if (isZero()) return BigInt(0);
        
        BigInt q = *this / other;
        BigInt r = *this - q * other;
        // Truncation toward zero means remainder has same sign as dividend
        // Our division already does truncation toward zero via the sign handling
        return r;
    }
    
    std::string toString() const {
        if (isZero()) return "0";
        std::string s;
        if (negative) s += "-";
        s += std::to_string(digits.back());
        for (int i = (int)digits.size() - 2; i >= 0; i--) {
            std::string part = std::to_string(digits[i]);
            s += std::string(BASE_DIGITS - part.length(), '0') + part;
        }
        return s;
    }
};

// Parser
struct Parser {
    std::string input;
    size_t pos;
    
    Parser(const std::string& s) : input(s), pos(0) {}
    
    void skipSpaces() {
        while (pos < input.size() && isspace(input[pos])) pos++;
    }
    
    bool match(char c) {
        skipSpaces();
        if (pos < input.size() && input[pos] == c) {
            pos++;
            return true;
        }
        return false;
    }
    
    bool peekIsDigit() {
        skipSpaces();
        return pos < input.size() && isdigit(input[pos]);
    }
    
    BigInt parseNumber() {
        skipSpaces();
        size_t start = pos;
        while (pos < input.size() && isdigit(input[pos])) pos++;
        if (start == pos) throw std::runtime_error("parse error");
        return BigInt(input.substr(start, pos - start));
    }
    
    BigInt parseAtom() {
        skipSpaces();
        if (match('(')) {
            BigInt v = parseExpr();
            if (!match(')')) throw std::runtime_error("parse error");
            return v;
        } else if (peekIsDigit()) {
            return parseNumber();
        } else {
            throw std::runtime_error("parse error");
        }
    }
    
    BigInt parseUnary() {
        skipSpaces();
        if (match('-')) {
            return -parseUnary();
        } else {
            return parseAtom();
        }
    }
    
    BigInt parseTerm() {
        BigInt left = parseUnary();
        while (true) {
            skipSpaces();
            if (match('*')) {
                left = left * parseUnary();
            } else if (match('/')) {
                left = left / parseUnary();
            } else if (match('%')) {
                left = left % parseUnary();
            } else {
                break;
            }
        }
        return left;
    }
    
    BigInt parseExpr() {
        BigInt left = parseTerm();
        while (true) {
            skipSpaces();
            if (match('+')) {
                left = left + parseTerm();
            } else if (match('-')) {
                left = left - parseTerm();
            } else {
                break;
            }
        }
        return left;
    }
    
    BigInt parse() {
        skipSpaces();
        if (pos >= input.size()) throw std::runtime_error("empty expression");
        BigInt result = parseExpr();
        skipSpaces();
        if (pos < input.size()) throw std::runtime_error("trailing characters");
        return result;
    }
};

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    
    std::string line;
    while (std::getline(std::cin, line)) {
        // Check if blank line
        bool all_space = true;
        for (char c : line) {
            if (!isspace(c)) {
                all_space = false;
                break;
            }
        }
        if (all_space) continue;
        
        try {
            Parser p(line);
            BigInt result = p.parse();
            std::cout << result.toString() << "\n";
        } catch (const std::exception& e) {
            std::string msg = e.what();
            if (msg.find("div0") != std::string::npos) {
                std::cout << "ERR div0\n";
            } else {
                std::cout << "ERR parse\n";
            }
        }
    }
    
    return 0;
}
