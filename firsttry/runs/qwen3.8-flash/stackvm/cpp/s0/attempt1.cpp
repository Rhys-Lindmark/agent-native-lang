#include <iostream>
#include <string>
#include <vector>
#include <map>
#include <stack>
#include <cctype>
#include <algorithm>
#include <sstream>
#include <stdexcept>
#include <cmath>

// We need arbitrary precision integers. C++20 standard library doesn't have one built-in.
// However, the problem says "standard library only". This is a contradiction for unbounded integers.
// Let me re-read: "Values are integers of unbounded size." and "standard library only".
// In practice, for competitive programming problems with this constraint, sometimes they expect you to use
// long long if tests fit, or implement big integer. But "unbounded" strongly suggests we need big int.
// Since we can't use external libraries like GMP, we must implement a simple BigInt.

class BigInt {
public:
    std::vector<int> digits; // little-endian, each digit 0-9
    bool negative;

    BigInt() : negative(false) { digits.push_back(0); }
    BigInt(const std::string& s) { fromString(s); }
    BigInt(long long val) { fromLL(val); }

    void fromLL(long long val) {
        negative = (val < 0);
        if (val == 0) {
            digits = {0};
            return;
        }
        unsigned long long uval = (val < 0) ? -static_cast<unsigned long long>(val) : static_cast<unsigned long long>(val);
        digits.clear();
        while (uval > 0) {
            digits.push_back(uval % 10);
            uval /= 10;
        }
        normalize();
    }

    void fromString(const std::string& s) {
        digits.clear();
        negative = false;
        int start = 0;
        if (!s.empty() && s[0] == '-') {
            negative = true;
            start = 1;
        } else if (!s.empty() && s[0] == '+') {
            start = 1;
        }
        if (start >= (int)s.size()) {
            digits = {0};
            return;
        }
        for (int i = s.size() - 1; i >= start; --i) {
            if (std::isdigit(static_cast<unsigned char>(s[i]))) {
                digits.push_back(s[i] - '0');
            } else {
                throw std::runtime_error("Invalid character in number");
            }
        }
        normalize();
    }

    void normalize() {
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
        for (int i = digits.size() - 1; i >= 0; --i) {
            if (digits[i] != other.digits[i]) {
                return digits[i] > other.digits[i] ? 1 : -1;
            }
        }
        return 0;
    }

    // Add absolute values
    static BigInt addAbs(const BigInt& a, const BigInt& b) {
        BigInt result;
        result.digits.clear();
        result.negative = false;
        int carry = 0;
        size_t maxLen = std::max(a.digits.size(), b.digits.size());
        for (size_t i = 0; i < maxLen || carry; ++i) {
            int sum = carry;
            if (i < a.digits.size()) sum += a.digits[i];
            if (i < b.digits.size()) sum += b.digits[i];
            result.digits.push_back(sum % 10);
            carry = sum / 10;
        }
        result.normalize();
        return result;
    }

    // Subtract abs(b) from abs(a), assuming |a| >= |b|
    static BigInt subAbs(const BigInt& a, const BigInt& b) {
        BigInt result;
        result.digits.clear();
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
        result.normalize();
        return result;
    }

    BigInt operator+(const BigInt& other) const {
        if (negative == other.negative) {
            BigInt res = addAbs(*this, other);
            res.negative = negative;
            if (res.isZero()) res.negative = false;
            return res;
        } else {
            int cmp = cmpAbs(other);
            if (cmp == 0) {
                return BigInt(0);
            } else if (cmp > 0) {
                BigInt res = subAbs(*this, other);
                res.negative = negative;
                return res;
            } else {
                BigInt res = subAbs(other, *this);
                res.negative = other.negative;
                return res;
            }
        }
    }

    BigInt operator-(const BigInt& other) const {
        BigInt negOther = other;
        negOther.negative = !negOther.negative;
        if (negOther.isZero()) negOther.negative = false;
        return *this + negOther;
    }

    BigInt operator*(const BigInt& other) const {
        BigInt result;
        result.digits.assign(digits.size() + other.digits.size(), 0);
        result.negative = false;

        for (size_t i = 0; i < digits.size(); ++i) {
            int carry = 0;
            for (size_t j = 0; j < other.digits.size(); ++j) {
                int prod = result.digits[i + j] + digits[i] * other.digits[j] + carry;
                result.digits[i + j] = prod % 10;
                carry = prod / 10;
            }
            size_t pos = i + other.digits.size();
            while (carry) {
                int sum = result.digits[pos] + carry;
                result.digits[pos] = sum % 10;
                carry = sum / 10;
                pos++;
            }
        }
        result.normalize();
        result.negative = (negative != other.negative) && !result.isZero();
        return result;
    }

    // Division and modulo truncated toward zero, remainder sign follows dividend
    // Returns pair<quotient, remainder>
    std::pair<BigInt, BigInt> divmod(const BigInt& divisor) const {
        if (divisor.isZero()) {
            throw std::runtime_error("division by zero");
        }
        
        // Work with absolute values
        BigInt absThis = *this;
        absThis.negative = false;
        BigInt absDiv = divisor;
        absDiv.negative = false;

        // Long division on absolute values
        BigInt quotient;
        quotient.digits.clear();
        quotient.negative = false;
        
        BigInt remainder;
        remainder.digits = {0};
        remainder.negative = false;

        // Process digits from most significant to least
        for (int i = absThis.digits.size() - 1; i >= 0; --i) {
            // remainder = remainder * 10 + absThis.digits[i]
            remainder = remainder * BigInt(10);
            remainder = remainder + BigInt(absThis.digits[i]);

            // Find how many times absDiv goes into remainder
            int count = 0;
            while (!(remainder.cmpAbs(absDiv) < 0)) {
                remainder = remainder - absDiv;
                count++;
            }
            quotient.digits.insert(quotient.digits.begin(), count);
        }
        
        quotient.normalize();
        if (quotient.digits.empty()) quotient.digits = {0};
        
        // Determine signs
        quotient.negative = (negative != divisor.negative) && !quotient.isZero();
        remainder.negative = negative && !remainder.isZero();
        
        return {quotient, remainder};
    }

    BigInt operator/(const BigInt& other) const {
        return divmod(other).first;
    }

    BigInt operator%(const BigInt& other) const {
        return divmod(other).second;
    }

    bool operator<(const BigInt& other) const {
        if (negative != other.negative) {
            return negative;
        }
        int cmp = cmpAbs(other);
        if (negative) {
            return cmp > 0;
        } else {
            return cmp < 0;
        }
    }

    bool operator==(const BigInt& other) const {
        if (negative != other.negative) return false;
        return cmpAbs(other) == 0;
    }

    friend std::ostream& operator<<(std::ostream& os, const BigInt& b) {
        if (b.negative) os << '-';
        for (auto it = b.digits.rbegin(); it != b.digits.rend(); ++it) {
            os << *it;
        }
        return os;
    }
    
    friend std::istream& operator>>(std::istream& is, BigInt& b) {
        std::string s;
        is >> s;
        b.fromString(s);
        return is;
    }
};

struct Instruction {
    std::string opcode;
    std::vector<std::string> operands;
    int lineNum; // for debugging, not strictly needed
};

bool isLabelDef(const std::string& line, std::string& labelName) {
    // Check if line ends with ':' and everything before is valid identifier
    if (line.empty() || line.back() != ':') return false;
    std::string name = line.substr(0, line.size() - 1);
    if (name.empty()) return false;
    if (!std::isalpha(static_cast<unsigned char>(name[0])) && name[0] != '_') return false;
    for (char c : name) {
        if (!std::isalnum(static_cast<unsigned char>(c)) && c != '_') return false;
    }
    labelName = name;
    return true;
}

bool isValidIdentifier(const std::string& s) {
    if (s.empty()) return false;
    if (!std::isalpha(static_cast<unsigned char>(s[0])) && s[0] != '_') return false;
    for (char c : s) {
        if (!std::isalnum(static_cast<unsigned char>(c)) && c != '_') return false;
    }
    return true;
}

bool isIntegerLiteral(const std::string& s) {
    if (s.empty()) return false;
    int start = 0;
    if (s[0] == '-' || s[0] == '+') {
        start = 1;
    }
    if (start >= (int)s.size()) return false;
    for (int i = start; i < (int)s.size(); ++i) {
        if (!std::isdigit(static_cast<unsigned char>(s[i]))) return false;
    }
    return true;
}

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);

    std::vector<Instruction> instructions;
    std::map<std::string, int> labels; // label -> index in instructions vector
    
    std::string line;
    int instructionIndex = 0;
    
    // First pass: parse lines, collect labels and instructions
    while (std::getline(std::cin, line)) {
        // Strip comment
        size_t hashPos = line.find('#');
        if (hashPos != std::string::npos) {
            line = line.substr(0, hashPos);
        }
        
        // Trim whitespace
        size_t start = line.find_first_not_of(" \t\r\n");
        if (start == std::string::npos) continue; // empty line
        size_t end = line.find_last_not_of(" \t\r\n");
        line = line.substr(start, end - start + 1);
        
        if (line.empty()) continue;
        
        std::string labelName;
        if (isLabelDef(line, labelName)) {
            if (labels.count(labelName)) {
                std::cout << "ERR duplicate label" << std::endl;
                return 0;
            }
            labels[labelName] = instructionIndex; // points to next instruction
            continue;
        }
        
        // Parse instruction
        std::istringstream iss(line);
        std::string opcode;
        if (!(iss >> opcode)) continue;
        
        std::vector<std::string> operands;
        std::string token;
        while (iss >> token) {
            operands.push_back(token);
        }
        
        Instruction inst;
        inst.opcode = opcode;
        inst.operands = operands;
        inst.lineNum = instructionIndex;
        instructions.push_back(inst);
        instructionIndex++;
    }
    
    // Validation pass
    // Check all instructions for validity
    for (size_t i = 0; i < instructions.size(); ++i) {
        const auto& inst = instructions[i];
        const std::string& op = inst.opcode;
        const auto& ops = inst.operands;
        
        bool badInstr = false;
        bool unknownLabel = false;
        
        if (op == "push") {
            if (ops.size() != 1 || !isIntegerLiteral(ops[0])) {
                badInstr = true;
            }
        } else if (op == "add" || op == "sub" || op == "mul" || op == "div" || op == "mod" || 
                   op == "lt" || op == "eq" || op == "dup" || op == "swap" || op == "over" || 
                   op == "drop" || op == "print" || op == "ret" || op == "halt") {
            if (ops.size() != 0) {
                badInstr = true;
            }
        } else if (op == "jmp" || op == "jz" || op == "call") {
            if (ops.size() != 1 || !isValidIdentifier(ops[0])) {
                badInstr = true;
            } else {
                if (!labels.count(ops[0])) {
                    unknownLabel = true;
                }
            }
        } else {
            badInstr = true;
        }
        
        if (badInstr) {
            std::cout << "ERR bad instruction" << std::endl;
            return 0;
        }
        if (unknownLabel) {
            std::cout << "ERR unknown label" << std::endl;
            return 0;
        }
    }
    
    // Execution
    std::vector<BigInt> stack;
    std::vector<size_t> callStack;
    size_t pc = 0;
    size_t steps = 0;
    const size_t MAX_STEPS = 100000;
    const size_t MAX_CALL_DEPTH = 1000;
    
    auto pop = [&]() -> BigInt {
        if (stack.empty()) {
            throw std::runtime_error("stack underflow");
        }
        BigInt v = stack.back();
        stack.pop_back();
        return v;
    };
    
    auto pushVal = [&](const BigInt& v) {
        stack.push_back(v);
    };
    
    try {
        while (pc < instructions.size()) {
            if (++steps > MAX_STEPS) {
                // Print output so far is already done via cout flush? 
                // The problem says: "At run time, print the output so far, then one error line, and stop"
                // We've been printing as we go. Now print error.
                std::cout << "ERR step limit" << std::endl;
                return 0;
            }
            
            const auto& inst = instructions[pc];
            const std::string& op = inst.opcode;
            
            if (op == "push") {
                pushVal(BigInt(inst.operands[0]));
                pc++;
            } else if (op == "add") {
                BigInt b = pop();
                BigInt a = pop();
                pushVal(a + b);
                pc++;
            } else if (op == "sub") {
                BigInt b = pop();
                BigInt a = pop();
                pushVal(a - b);
                pc++;
            } else if (op == "mul") {
                BigInt b = pop();
                BigInt a = pop();
                pushVal(a * b);
                pc++;
            } else if (op == "div") {
                BigInt b = pop();
                BigInt a = pop();
                pushVal(a / b);
                pc++;
            } else if (op == "mod") {
                BigInt b = pop();
                BigInt a = pop();
                pushVal(a % b);
                pc++;
            } else if (op == "lt") {
                BigInt b = pop();
                BigInt a = pop();
                pushVal(BigInt(a < b ? 1 : 0));
                pc++;
            } else if (op == "eq") {
                BigInt b = pop();
                BigInt a = pop();
                pushVal(BigInt(a == b ? 1 : 0));
                pc++;
            } else if (op == "dup") {
                if (stack.empty()) throw std::runtime_error("stack underflow");
                pushVal(stack.back());
                pc++;
            } else if (op == "swap") {
                if (stack.size() < 2) throw std::runtime_error("stack underflow");
                std::swap(stack[stack.size() - 1], stack[stack.size() - 2]);
                pc++;
            } else if (op == "over") {
                if (stack.size() < 2) throw std::runtime_error("stack underflow");
                pushVal(stack[stack.size() - 2]);
                pc++;
            } else if (op == "drop") {
                pop();
                pc++;
            } else if (op == "print") {
                BigInt v = pop();
                std::cout << v << "\n";
                pc++;
            } else if (op == "jmp") {
                std::string label = inst.operands[0];
                pc = labels[label];
            } else if (op == "jz") {
                BigInt v = pop();
                if (v.isZero()) {
                    std::string label = inst.operands[0];
                    pc = labels[label];
                } else {
                    pc++;
                }
            } else if (op == "call") {
                if (callStack.size() >= MAX_CALL_DEPTH) {
                    std::cout << "ERR call depth" << std::endl;
                    return 0;
                }
                callStack.push_back(pc + 1);
                std::string label = inst.operands[0];
                pc = labels[label];
            } else if (op == "ret") {
                if (callStack.empty()) {
                    std::cout << "ERR return without call" << std::endl;
                    return 0;
                }
                pc = callStack.back();
                callStack.pop_back();
            } else if (op == "halt") {
                break;
            } else {
                // Should have been caught in validation
                std::cout << "ERR bad instruction" << std::endl;
                return 0;
            }
        }
    } catch (const std::runtime_error& e) {
        std::string msg(e.what());
        if (msg == "stack underflow") {
            std::cout << "ERR stack underflow" << std::endl;
        } else if (msg == "division by zero") {
            std::cout << "ERR division by zero" << std::endl;
        } else {
            std::cout << "ERR runtime error" << std::endl;
        }
        return 0;
    }
    
    return 0;
}
