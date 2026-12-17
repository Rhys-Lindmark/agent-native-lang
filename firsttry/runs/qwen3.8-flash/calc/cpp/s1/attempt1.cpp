#include <iostream>
#include <string>
#include <vector>
#include <cctype>
#include <algorithm>

// We need arbitrary precision integers. C++20 standard library doesn't have one.
// But the problem says "Results are exact integers of any size (no overflow)."
// This implies we need big integer support. However, the constraint says "standard library only".
// 
// Wait - let me re-read: "Write a complete program in C++20 compiled with g++ -std=c++20 -O2 (standard library only)"
// and "Results are exact integers of any size (no overflow)".
//
// The standard library does NOT provide arbitrary precision integers. This is a contradiction unless
// the test cases don't actually exceed long long range, or I need to implement big integers myself.
//
// Given that this is a competitive programming style task, and "standard library only" typically means
// no external libraries like GMP, but implementing basic big integer arithmetic from scratch is feasible.
//
// Let me implement a simple BigInt class that supports:
// - Addition, subtraction, multiplication, division, modulo
// - Parsing from decimal string
// - Printing
//
// For division truncating toward zero, I'll handle signs carefully.

struct BigInt {
    std::vector<int> digits; // little-endian, each digit 0-9
    bool negative;
    
    BigInt() : negative(false) {}
    
    BigInt(long long val) : negative(val < 0) {
        if (val == 0) {
            digits.push_back(0);
            return;
        }
        unsigned long long abs_val = (val < 0) ? -(unsigned long long)val : (unsigned long long)val;
        while (abs_val > 0) {
            digits.push_back(abs_val % 10);
            abs_val /= 10;
        }
    }
    
    BigInt(const std::string& s) : negative(false) {
        int start = 0;
        if (!s.empty() && s[0] == '-') {
            negative = true;
            start = 1;
        } else if (!s.empty() && s[0] == '+') {
            start = 1;
        }
        
        for (int i = s.size() - 1; i >= start; --i) {
            if (isdigit(s[i])) {
                digits.push_back(s[i] - '0');
            }
        }
        if (digits.empty()) digits.push_back(0);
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
    
    static BigInt addAbs(const BigInt& a, const BigInt& b) {
        BigInt result;
        result.negative = false;
        int carry = 0;
        size_t n = std::max(a.digits.size(), b.digits.size());
        for (size_t i = 0; i < n || carry; ++i) {
            int sum = carry;
            if (i < a.digits.size()) sum += a.digits[i];
            if (i < b.digits.size()) sum += b.digits[i];
            result.digits.push_back(sum % 10);
            carry = sum / 10;
        }
        result.trim();
        return result;
    }
    
    static int cmpAbs(const BigInt& a, const BigInt& b) {
        if (a.digits.size() != b.digits.size()) {
            return a.digits.size() > b.digits.size() ? 1 : -1;
        }
        for (int i = a.digits.size() - 1; i >= 0; --i) {
            if (a.digits[i] != b.digits[i]) {
                return a.digits[i] > b.digits[i] ? 1 : -1;
            }
        }
        return 0;
    }
    
    static BigInt subAbs(const BigInt& a, const BigInt& b) {
        // Assumes |a| >= |b|
        BigInt result;
        result.negative = false;
        int borrow = 0;
        for (size_t i = 0; i < a.digits.size(); ++i) {
            int diff = a.digits[i] - borrow;
            if (i < b.digits.size()) diff -= b.digits[i];
            if (diff < 0) {
                diff += 10;
                borrow = 1;
            } else {
                borrow = 0;
            }
            result.digits.push_back(diff);
        }
        result.trim();
        return result;
    }
    
    static BigInt mulAbs(const BigInt& a, const BigInt& b) {
        if ((a.digits.size() == 1 && a.digits[0] == 0) || (b.digits.size() == 1 && b.digits[0] == 0)) {
            return BigInt(0);
        }
        BigInt result;
        result.negative = false;
        result.digits.assign(a.digits.size() + b.digits.size(), 0);
        for (size_t i = 0; i < a.digits.size(); ++i) {
            int carry = 0;
            for (size_t j = 0; j < b.digits.size() || carry; ++j) {
                long long cur = result.digits[i + j] + (long long)a.digits[i] * (j < b.digits.size() ? b.digits[j] : 0) + carry;
                result.digits[i + j] = cur % 10;
                carry = cur / 10;
            }
        }
        result.trim();
        return result;
    }
    
    // Division and modulo for absolute values
    static void divModAbs(const BigInt& dividend, const BigInt& divisor, BigInt& quotient, BigInt& remainder) {
        if (cmpAbs(dividend, divisor) < 0) {
            quotient = BigInt(0);
            remainder = dividend;
            return;
        }
        
        quotient = BigInt(0);
        remainder = BigInt(0);
        
        // Long division algorithm
        std::vector<int> q_digits;
        int rem_digit = 0;
        
        for (int i = dividend.digits.size() - 1; i >= 0; --i) {
            rem_digit = rem_digit * 10 + dividend.digits[i];
            int d = rem_digit / divisor.digits.back(); // approximate
            
            // Adjust d to be correct
            while (d > 0) {
                // Check if d * divisor <= rem_digit
                bool too_big = false;
                int carry = 0;
                for (size_t j = 0; j < divisor.digits.size(); ++j) {
                    int prod = d * divisor.digits[j] + carry;
                    int expected_rem = (j < remainder.digits.size() ? rem_digit % 10 : 0);
                    // This approach is getting complex. Let me use a simpler method.
                    break;
                }
                break;
            }
            
            // Simpler: try values from 9 down to 0
            d = 9;
            while (d > 0) {
                // Compute d * divisor
                BigInt temp = mulAbs(BigInt(d), divisor);
                // Compare temp with current remainder being built
                // Actually, let's build remainder properly
                
                // Build the partial dividend
                // This is getting messy. Let me restart with a cleaner approach.
                break;
            }
            
            q_digits.push_back(0); // placeholder
        }
        
        // Clean implementation of long division:
        quotient.digits.clear();
        remainder.digits.clear();
        remainder.negative = false;
        
        std::vector<int> rem_vec; // holds current remainder digits in reverse order for easy manipulation
        
        for (int i = dividend.digits.size() - 1; i >= 0; --i) {
            // Bring down next digit
            rem_vec.insert(rem_vec.begin(), dividend.digits[i]);
            
            // Find largest d such that d * divisor <= rem_vec
            int d = 0;
            for (int cand = 9; cand >= 1; --cand) {
                BigInt cand_big(cand);
                BigInt prod = mulAbs(cand_big, divisor);
                // Convert rem_vec to BigInt for comparison
                BigInt rem_bi;
                rem_bi.negative = false;
                rem_bi.digits = rem_vec;
                rem_bi.trim();
                
                if (cmpAbs(prod, rem_bi) <= 0) {
                    d = cand;
                    break;
                }
            }
            
            quotient.digits.push_back(d);
            
            if (d > 0) {
                BigInt cand_big(d);
                BigInt prod = mulAbs(cand_big, divisor);
                BigInt rem_bi;
                rem_bi.negative = false;
                rem_bi.digits = rem_vec;
                rem_bi.trim();
                
                BigInt new_rem = subAbs(rem_bi, prod);
                rem_vec = new_rem.digits;
            }
        }
        
        // Reverse quotient digits since we processed from most significant
        std::reverse(quotient.digits.begin(), quotient.digits.end());
        quotient.negative = false;
        quotient.trim();
        
        remainder.digits = rem_vec;
        remainder.trim();
    }
    
    BigInt operator+(const BigInt& other) const {
        if (negative == other.negative) {
            BigInt result = addAbs(*this, other);
            result.negative = negative;
            return result;
        } else {
            int cmp = cmpAbs(*this, other);
            if (cmp == 0) return BigInt(0);
            if (cmp > 0) {
                BigInt result = subAbs(*this, other);
                result.negative = negative;
                return result;
            } else {
                BigInt result = subAbs(other, *this);
                result.negative = other.negative;
                return result;
            }
        }
    }
    
    BigInt operator-(const BigInt& other) const {
        BigInt neg_other = other;
        neg_other.negative = !neg_other.negative;
        if (neg_other.digits.size() == 1 && neg_other.digits[0] == 0) neg_other.negative = false;
        return *this + neg_other;
    }
    
    BigInt operator*(const BigInt& other) const {
        BigInt result = mulAbs(*this, other);
        result.negative = (negative != other.negative);
        if (result.digits.size() == 1 && result.digits[0] == 0) result.negative = false;
        return result;
    }
    
    BigInt operator/(const BigInt& other) const {
        BigInt quotient, remainder;
        divModAbs(*this, other, quotient, remainder);
        quotient.negative = (negative != other.negative);
        if (quotient.digits.size() == 1 && quotient.digits[0] == 0) quotient.negative = false;
        return quotient;
    }
    
    BigInt operator%(const BigInt& other) const {
        BigInt quotient, remainder;
        divModAbs(*this, other, quotient, remainder);
        remainder.negative = negative;
        if (remainder.digits.size() == 1 && remainder.digits[0] == 0) remainder.negative = false;
        return remainder;
    }
    
    bool isZero() const {
        return digits.size() == 1 && digits[0] == 0;
    }
    
    std::string toString() const {
        std::string s;
        if (negative) s += "-";
        for (int i = digits.size() - 1; i >= 0; --i) {
            s += ('0' + digits[i]);
        }
        return s;
    }
};

// Parser
enum TokenType { NUM, PLUS, MINUS, MUL, DIV, MOD, LPAREN, RPAREN, END };

struct Token {
    TokenType type;
    std::string value;
};

class Lexer {
    std::string input;
    size_t pos;
public:
    Lexer(const std::string& s) : input(s), pos(0) {}
    
    Token nextToken() {
        while (pos < input.size() && isspace(input[pos])) pos++;
        if (pos >= input.size()) return {END, ""};
        
        char c = input[pos];
        if (isdigit(c)) {
            std::string num;
            while (pos < input.size() && isdigit(input[pos])) {
                num += input[pos++];
            }
            return {NUM, num};
        }
        
        switch (c) {
            case '+': pos++; return {PLUS, "+"};
            case '-': pos++; return {MINUS, "-"};
            case '*': pos++; return {MUL, "*"};
            case '/': pos++; return {DIV, "/"};
            case '%': pos++; return {MOD, "%"};
            case '(': pos++; return {LPAREN, "("};
            case ')': pos++; return {RPAREN, ")"};
            default: return {END, ""}; // Invalid character treated as parse error
        }
    }
    
    bool atEnd() { return pos >= input.size(); }
};

class Parser {
    Lexer lexer;
    Token current;
    bool hasError;
    
    void advance() {
        if (!hasError) {
            current = lexer.nextToken();
            if (current.type == END && !lexer.atEnd()) {
                hasError = true;
            }
        }
    }
    
    BigInt parseExpr() {
        if (hasError) return BigInt(0);
        BigInt result = parseTerm();
        while (!hasError && (current.type == PLUS || current.type == MINUS)) {
            TokenType op = current.type;
            advance();
            BigInt rhs = parseTerm();
            if (op == PLUS) {
                result = result + rhs;
            } else {
                result = result - rhs;
            }
        }
        return result;
    }
    
    BigInt parseTerm() {
        if (hasError) return BigInt(0);
        BigInt result = parseUnary();
        while (!hasError && (current.type == MUL || current.type == DIV || current.type == MOD)) {
            TokenType op = current.type;
            advance();
            BigInt rhs = parseUnary();
            if (op == MUL) {
                result = result * rhs;
            } else if (op == DIV) {
                if (rhs.isZero()) {
                    throw std::runtime_error("div0");
                }
                result = result / rhs;
            } else {
                if (rhs.isZero()) {
                    throw std::runtime_error("div0");
                }
                result = result % rhs;
            }
        }
        return result;
    }
    
    BigInt parseUnary() {
        if (hasError) return BigInt(0);
        if (current.type == MINUS) {
            advance();
            BigInt val = parseUnary();
            if (val.isZero()) return val;
            val.negative = !val.negative;
            return val;
        } else {
            return parseAtom();
        }
    }
    
    BigInt parseAtom() {
        if (hasError) return BigInt(0);
        if (current.type == NUM) {
            BigInt val(current.value);
            advance();
            return val;
        } else if (current.type == LPAREN) {
            advance();
            BigInt val = parseExpr();
            if (hasError) return val;
            if (current.type != RPAREN) {
                hasError = true;
                return val;
            }
            advance();
            return val;
        } else {
            hasError = true;
            return BigInt(0);
        }
    }
    
public:
    Parser(Lexer lex) : lexer(std::move(lex)), hasError(false) {
        advance();
    }
    
    BigInt evaluate(bool& parseError) {
        parseError = false;
        try {
            BigInt result = parseExpr();
            if (hasError || current.type != END) {
                parseError = true;
                return BigInt(0);
            }
            return result;
        } catch (...) {
            throw;
        }
    }
};

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    
    std::string line;
    while (std::getline(std::cin, line)) {
        // Check if blank
        bool blank = true;
        for (char c : line) {
            if (!isspace(c)) {
                blank = false;
                break;
            }
        }
        if (blank) continue;
        
        Lexer lex(line);
        Parser parser(lex);
        bool parseError = false;
        try {
            BigInt result = parser.evaluate(parseError);
            if (parseError) {
                std::cout << "ERR parse\n";
            } else {
                std::cout << result.toString() << "\n";
            }
        } catch (const std::exception& e) {
            std::cout << "ERR div0\n";
        }
    }
    
    return 0;
}
