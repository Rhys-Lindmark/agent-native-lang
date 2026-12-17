#include <iostream>
#include <string>
#include <vector>
#include <map>
#include <set>
#include <algorithm>
#include <cctype>
#include <sstream>
#include <cmath>
#include <stdexcept>

// Big integer class for unbounded integers
struct BigInt {
    std::vector<int> digits; // little-endian, base 10^9
    int sign; // 1 for positive, -1 for negative, 0 for zero
    
    BigInt() : sign(0) {}
    
    BigInt(long long val) {
        if (val == 0) {
            sign = 0;
            return;
        }
        sign = (val > 0) ? 1 : -1;
        unsigned long long abs_val = (val > 0) ? (unsigned long long)val : -(unsigned long long)val;
        while (abs_val > 0) {
            digits.push_back(abs_val % 1000000000);
            abs_val /= 1000000000;
        }
    }
    
    BigInt(const std::string& s) {
        if (s.empty()) {
            sign = 0;
            return;
        }
        size_t pos = 0;
        bool neg = false;
        if (s[0] == '-') {
            neg = true;
            pos = 1;
        } else if (s[0] == '+') {
            pos = 1;
        }
        
        if (pos >= s.size()) {
            throw std::runtime_error("invalid number");
        }
        
        // Check if all remaining chars are digits
        for (size_t i = pos; i < s.size(); ++i) {
            if (!std::isdigit(static_cast<unsigned char>(s[i]))) {
                throw std::runtime_error("invalid number");
            }
        }
        
        sign = neg ? -1 : 1;
        // Parse from right to left in chunks of 9 digits
        std::string num_str = s.substr(pos);
        for (int i = num_str.size() - 1; i >= 0; i -= 9) {
            int start = std::max(0, i - 8);
            std::string chunk = num_str.substr(start, i - start + 1);
            int val = std::stoi(chunk);
            digits.push_back(val);
        }
        normalize();
    }
    
    void normalize() {
        while (!digits.empty() && digits.back() == 0) {
            digits.pop_back();
        }
        if (digits.empty()) {
            sign = 0;
        }
    }
    
    static const int BASE = 1000000000;
    
    bool isZero() const {
        return sign == 0 || digits.empty();
    }
    
    // Compare absolute values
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
    
    int compare(const BigInt& other) const {
        if (sign != other.sign) {
            return sign > other.sign ? 1 : -1;
        }
        if (sign == 0) return 0;
        int c = cmpAbs(*this, other);
        return sign > 0 ? c : -c;
    }
    
    bool operator<(const BigInt& other) const {
        return compare(other) < 0;
    }
    
    bool operator==(const BigInt& other) const {
        return compare(other) == 0;
    }
    
    bool operator!=(const BigInt& other) const {
        return !(*this == other);
    }
    
    BigInt operator+(const BigInt& other) const {
        if (isZero()) return other;
        if (other.isZero()) return *this;
        
        BigInt result;
        if (sign == other.sign) {
            result.sign = sign;
            addAbs(result.digits, digits, other.digits);
        } else {
            int c = cmpAbs(*this, other);
            if (c == 0) {
                result.sign = 0;
                return result;
            }
            if (c > 0) {
                result.sign = sign;
                subAbs(result.digits, digits, other.digits);
            } else {
                result.sign = other.sign;
                subAbs(result.digits, other.digits, digits);
            }
        }
        result.normalize();
        return result;
    }
    
    BigInt operator-(const BigInt& other) const {
        BigInt neg_other = other;
        if (!neg_other.isZero()) {
            neg_other.sign = -neg_other.sign;
        }
        return *this + neg_other;
    }
    
    BigInt operator*(const BigInt& other) const {
        if (isZero() || other.isZero()) {
            return BigInt(0);
        }
        
        BigInt result;
        result.sign = sign * other.sign;
        mulAbs(result.digits, digits, other.digits);
        result.normalize();
        return result;
    }
    
    // Division and modulo truncated toward zero
    // Returns quotient, sets remainder via reference
    BigInt divmod(const BigInt& other, BigInt& rem) const {
        if (other.isZero()) {
            throw std::runtime_error("division by zero");
        }
        if (isZero()) {
            rem = BigInt(0);
            return BigInt(0);
        }
        
        int q_sign = sign * other.sign;
        BigInt abs_this = *this;
        abs_this.sign = 1;
        BigInt abs_other = other;
        abs_other.sign = 1;
        
        std::vector<int> dividend_digits = abs_this.digits;
        std::vector<int> divisor_digits = abs_other.digits;
        
        // Initialize remainder as 0
        std::vector<int> current_rem;
        std::vector<int> quotient_digits(dividend_digits.size(), 0);
        
        // Process from most significant digit to least
        for (int i = dividend_digits.size() - 1; i >= 0; --i) {
            // Multiply current_rem by BASE and add dividend_digits[i]
            shiftLeft(current_rem);
            addToDigits(current_rem, dividend_digits[i]);
            
            // Find how many times divisor fits into current_rem
            int count = 0;
            while (cmpAbsVec(current_rem, divisor_digits) >= 0) {
                subFromDigits(current_rem, divisor_digits);
                count++;
            }
            quotient_digits[i] = count;
        }
        
        // Now set up result
        BigInt quotient;
        quotient.digits = quotient_digits;
        quotient.normalize();
        
        if (q_sign < 0 && !quotient.isZero()) {
            quotient.sign = -1;
        } else if (quotient.isZero()) {
            quotient.sign = 0;
        }
        
        // Remainder has sign of dividend (per problem statement: "remainder with the sign of a")
        rem = BigInt();
        rem.digits = current_rem;
        rem.sign = (current_rem.empty() || (current_rem.size() == 1 && current_rem[0] == 0)) ? 0 : sign;
        rem.normalize();
        
        return quotient;
    }
    
    BigInt operator/(const BigInt& other) const {
        BigInt rem;
        return divmod(other, rem);
    }
    
    BigInt operator%(const BigInt& other) const {
        BigInt rem;
        divmod(other, rem);
        return rem;
    }
    
    // Helper functions for vector operations
    static void addAbs(std::vector<int>& result, const std::vector<int>& a, const std::vector<int>& b) {
        result.clear();
        int carry = 0;
        size_t max_len = std::max(a.size(), b.size());
        for (size_t i = 0; i < max_len; ++i) {
            int da = (i < a.size()) ? a[i] : 0;
            int db = (i < b.size()) ? b[i] : 0;
            int sum = da + db + carry;
            result.push_back(sum % BASE);
            carry = sum / BASE;
        }
        if (carry) {
            result.push_back(carry);
        }
    }
    
    static void subAbs(std::vector<int>& result, const std::vector<int>& a, const std::vector<int>& b) {
        // Assumes a >= b in absolute value
        result.clear();
        int borrow = 0;
        for (size_t i = 0; i < a.size(); ++i) {
            int da = a[i];
            int db = (i < b.size()) ? b[i] : 0;
            int diff = da - db - borrow;
            if (diff < 0) {
                diff += BASE;
                borrow = 1;
            } else {
                borrow = 0;
            }
            result.push_back(diff);
        }
        // Remove leading zeros
        while (!result.empty() && result.back() == 0) {
            result.pop_back();
        }
    }
    
    static void mulAbs(std::vector<int>& result, const std::vector<int>& a, const std::vector<int>& b) {
        result.assign(a.size() + b.size(), 0);
        for (size_t i = 0; i < a.size(); ++i) {
            long long carry = 0;
            for (size_t j = 0; j < b.size(); ++j) {
                long long cur = result[i + j] + (long long)a[i] * b[j] + carry;
                result[i + j] = cur % BASE;
                carry = cur / BASE;
            }
            size_t pos = i + b.size();
            while (carry > 0) {
                long long cur = result[pos] + carry;
                result[pos] = cur % BASE;
                carry = cur / BASE;
                pos++;
            }
        }
    }
    
    static int cmpAbsVec(const std::vector<int>& a, const std::vector<int>& b) {
        if (a.size() != b.size()) {
            return a.size() > b.size() ? 1 : -1;
        }
        for (int i = a.size() - 1; i >= 0; --i) {
            if (a[i] != b[i]) {
                return a[i] > b[i] ? 1 : -1;
            }
        }
        return 0;
    }
    
    static void shiftLeft(std::vector<int>& v) {
        if (v.empty()) return;
        v.insert(v.begin(), 0);
    }
    
    static void addToDigits(std::vector<int>& v, int x) {
        if (x == 0) return;
        if (v.empty()) {
            v.push_back(x);
            return;
        }
        long long sum = (long long)v[0] + x;
        v[0] = sum % BASE;
        long long carry = sum / BASE;
        for (size_t i = 1; carry > 0 && i < v.size(); ++i) {
            sum = (long long)v[i] + carry;
            v[i] = sum % BASE;
            carry = sum / BASE;
        }
        if (carry > 0) {
            v.push_back(carry);
        }
    }
    
    static void subFromDigits(std::vector<int>& v, const std::vector<int>& b) {
        int borrow = 0;
        for (size_t i = 0; i < b.size(); ++i) {
            int diff = v[i] - b[i] - borrow;
            if (diff < 0) {
                diff += BASE;
                borrow = 1;
            } else {
                borrow = 0;
            }
            v[i] = diff;
        }
        for (size_t i = b.size(); i < v.size() && borrow; ++i) {
            int diff = v[i] - borrow;
            if (diff < 0) {
                diff += BASE;
                borrow = 1;
            } else {
                borrow = 0;
            }
            v[i] = diff;
        }
        while (!v.empty() && v.back() == 0) {
            v.pop_back();
        }
    }
    
    std::string toString() const {
        if (isZero()) return "0";
        std::string s;
        if (sign < 0) s += "-";
        // Most significant digit first
        s += std::to_string(digits.back());
        for (int i = (int)digits.size() - 2; i >= 0; --i) {
            std::string chunk = std::to_string(digits[i]);
            // Pad with leading zeros to make it 9 digits
            s += std::string(9 - chunk.length(), '0') + chunk;
        }
        return s;
    }
};

std::ostream& operator<<(std::ostream& os, const BigInt& b) {
    os << b.toString();
    return os;
}

struct Instruction {
    enum Op { PUSH, ADD, SUB, MUL, DIV, MOD, LT, EQ, DUP, SWAP, OVER, DROP, PRINT, JMP, JZ, CALL, RET, HALT };
    Op op;
    BigInt val; // for push
    std::string label; // for jmp, jz, call
    
    Instruction(Op o) : op(o) {}
};

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    
    std::string line;
    std::vector<std::string> raw_lines;
    
    // Read all lines
    while (std::getline(std::cin, line)) {
        raw_lines.push_back(line);
    }
    
    struct ParsedLine {
        bool is_label;
        std::string name; // label name if is_label
        std::string content; // instruction content if not label
    };
    
    std::vector<ParsedLine> parsed_lines;
    std::set<std::string> defined_labels_set;
    
    // Pass 1: Strip comments/whitespace, identify labels, check duplicates
    for (auto& l : raw_lines) {
        // Strip comment
        size_t hash_pos = l.find('#');
        if (hash_pos != std::string::npos) {
            l = l.substr(0, hash_pos);
        }
        
        // Trim whitespace
        size_t start = l.find_first_not_of(" \t\r\n");
        if (start == std::string::npos) continue; // empty line
        size_t end = l.find_last_not_of(" \t\r\n");
        l = l.substr(start, end - start + 1);
        
        if (l.empty()) continue;
        
        // Check if it's a label definition: name:
        if (l.back() == ':') {
            std::string name = l.substr(0, l.size() - 1);
            // Validate name pattern: letter or underscore, then letters, digits, underscores
            bool valid = !name.empty();
            if (valid) {
                if (!(std::isalpha(static_cast<unsigned char>(name[0])) || name[0] == '_')) valid = false;
                for (char c : name) {
                    if (!(std::isalnum(static_cast<unsigned char>(c)) || c == '_')) {
                        valid = false;
                        break;
                    }
                }
            }
            
            if (valid) {
                if (defined_labels_set.count(name)) {
                    std::cout << "ERR duplicate label" << std::endl;
                    return 0;
                }
                defined_labels_set.insert(name);
                ParsedLine pl;
                pl.is_label = true;
                pl.name = name;
                parsed_lines.push_back(pl);
                continue;
            }
        }
        
        // It's an instruction (or invalid label which will be treated as bad instruction later if it doesn't parse correctly)
        // Actually, if it ends with ':' but isn't a valid label, it's just a string. 
        // If we try to parse "bad:" as an opcode, it will fail.
        ParsedLine pl;
        pl.is_label = false;
        pl.content = l;
        parsed_lines.push_back(pl);
    }
    
    // Build map of Label -> Index
    // We need to know the index of the *next instruction* for each label.
    std::map<std::string, size_t> label_to_index;
    std::vector<Instruction> program;
    
    size_t instr_count = 0;
    for (auto& pl : parsed_lines) {
        if (pl.is_label) {
            label_to_index[pl.name] = instr_count;
        } else {
            instr_count++;
        }
    }
    
    // Pass 2: Parse instructions and validate syntax/labels
    // We iterate through parsed_lines again.
    // Note: We must check errors in the order specified:
    // 1. Duplicate label (already done)
    // 2. Bad instruction (unknown opcode, wrong operand count, push operand not integer) OR Unknown label (jmp/jz/call to undefined).
    // The spec says: "scanning instructions in order, ERR bad instruction ... or ERR unknown label".
    // This implies we process instructions one by one. If an instruction has multiple problems?
    // Usually "bad instruction" covers syntax. "Unknown label" covers semantic link.
    // Let's assume standard precedence: Syntax errors first? Or just report the first error encountered per instruction?
    // The prompt says: "on the first problem print only that error".
    // So we scan instructions in order. For each instruction, we determine if it's bad or references unknown label.
    
    for (auto& pl : parsed_lines) {
        if (pl.is_label) continue;
        
        std::istringstream iss(pl.content);
        std::string opcode;
        if (!(iss >> opcode)) {
            std::cout << "ERR bad instruction" << std::endl;
            return 0;
        }
        
        Instruction inst(Instruction::PUSH); // default
        
        bool is_jump_call = false;
        
        if (opcode == "push") {
            std::string val_str;
            if (!(iss >> val_str)) {
                std::cout << "ERR bad instruction" << std::endl;
                return 0;
            }
            std::string extra;
            if (iss >> extra) {
                std::cout << "ERR bad instruction" << std::endl;
                return 0;
            }
            
            try {
                inst.op = Instruction::PUSH;
                inst.val = BigInt(val_str);
            } catch (...) {
                std::cout << "ERR bad instruction" << std::endl;
                return 0;
            }
        } else if (opcode == "add" || opcode == "sub" || opcode == "mul" || 
                   opcode == "div" || opcode == "mod" || opcode == "lt" || opcode == "eq" ||
                   opcode == "dup" || opcode == "swap" || opcode == "over" || opcode == "drop" ||
                   opcode == "print" || opcode == "ret" || opcode == "halt") {
            
            std::string extra;
            if (iss >> extra) {
                std::cout << "ERR bad instruction" << std::endl;
                return 0;
            }
            
            if (opcode == "add") inst.op = Instruction::ADD;
            else if (opcode == "sub") inst.op = Instruction::SUB;
            else if (opcode == "mul") inst.op = Instruction::MUL;
            else if (opcode == "div") inst.op = Instruction::DIV;
            else if (opcode == "mod") inst.op = Instruction::MOD;
            else if (opcode == "lt") inst.op = Instruction::LT;
            else if (opcode == "eq") inst.op = Instruction::EQ;
            else if (opcode == "dup") inst.op = Instruction::DUP;
            else if (opcode == "swap") inst.op = Instruction::SWAP;
            else if (opcode == "over") inst.op = Instruction::OVER;
            else if (opcode == "drop") inst.op = Instruction::DROP;
            else if (opcode == "print") inst.op = Instruction::PRINT;
            else if (opcode == "ret") inst.op = Instruction::RET;
            else if (opcode == "halt") inst.op = Instruction::HALT;
            
        } else if (opcode == "jmp" || opcode == "jz" || opcode == "call") {
            std::string lbl;
            if (!(iss >> lbl)) {
                std::cout << "ERR bad instruction" << std::endl;
                return 0;
            }
            std::string extra;
            if (iss >> extra) {
                std::cout << "ERR bad instruction" << std::endl;
                return 0;
            }
            
            // Check if label exists
            if (!label_to_index.count(lbl)) {
                std::cout << "ERR unknown label" << std::endl;
                return 0;
            }
            
            if (opcode == "jmp") inst.op = Instruction::JMP;
            else if (opcode == "jz") inst.op = Instruction::JZ;
            else if (opcode == "call") inst.op = Instruction::CALL;
            
            inst.label = lbl;
            is_jump_call = true;
        } else {
            std::cout << "ERR bad instruction" << std::endl;
            return 0;
        }
        
        program.push_back(inst);
    }
    
    // Execution phase
    std::vector<BigInt> stack;
    std::vector<size_t> call_stack; // stores return positions (index after call instruction)
    size_t pc = 0;
    size_t step_count = 0;
    const size_t MAX_STEPS = 100000;
    const size_t MAX_CALL_DEPTH = 1000;
    
    auto printErrorAndExit = [&](const std::string& err) {
        std::cout << err << std::endl;
        exit(0);
    };
    
    while (pc < program.size()) {
        if (step_count >= MAX_STEPS) {
            printErrorAndExit("ERR step limit");
        }
        step_count++;
        
        const Instruction& inst = program[pc];
        
        switch (inst.op) {
            case Instruction::PUSH:
                stack.push_back(inst.val);
                pc++;
                break;
                
            case Instruction::ADD: {
                if (stack.size() < 2) {
                    printErrorAndExit("ERR stack underflow");
                }
                BigInt b = stack.back(); stack.pop_back();
                BigInt a = stack.back(); stack.pop_back();
                stack.push_back(a + b);
                pc++;
                break;
            }
                
            case Instruction::SUB: {
                if (stack.size() < 2) {
                    printErrorAndExit("ERR stack underflow");
                }
                BigInt b = stack.back(); stack.pop_back();
                BigInt a = stack.back(); stack.pop_back();
                stack.push_back(a - b);
                pc++;
                break;
            }
                
            case Instruction::MUL: {
                if (stack.size() < 2) {
                    printErrorAndExit("ERR stack underflow");
                }
                BigInt b = stack.back(); stack.pop_back();
                BigInt a = stack.back(); stack.pop_back();
                stack.push_back(a * b);
                pc++;
                break;
            }
                
            case Instruction::DIV: {
                if (stack.size() < 2) {
                    printErrorAndExit("ERR stack underflow");
                }
                BigInt b = stack.back(); stack.pop_back();
                BigInt a = stack.back(); stack.pop_back();
                if (b.isZero()) {
                    printErrorAndExit("ERR division by zero");
                }
                try {
                    BigInt rem;
                    BigInt q = a.divmod(b, rem);
                    stack.push_back(q);
                } catch (...) {
                    printErrorAndExit("ERR division by zero");
                }
                pc++;
                break;
            }
                
            case Instruction::MOD: {
                if (stack.size() < 2) {
                    printErrorAndExit("ERR stack underflow");
                }
                BigInt b = stack.back(); stack.pop_back();
                BigInt a = stack.back(); stack.pop_back();
                if (b.isZero()) {
                    printErrorAndExit("ERR division by zero");
                }
                try {
                    BigInt rem;
                    a.divmod(b, rem);
                    stack.push_back(rem);
                } catch (...) {
                    printErrorAndExit("ERR division by zero");
                }
                pc++;
                break;
            }
                
            case Instruction::LT: {
                if (stack.size() < 2) {
                    printErrorAndExit("ERR stack underflow");
                }
                BigInt b = stack.back(); stack.pop_back();
                BigInt a = stack.back(); stack.pop_back();
                stack.push_back(BigInt(a < b ? 1 : 0));
                pc++;
                break;
            }
                
            case Instruction::EQ: {
                if (stack.size() < 2) {
                    printErrorAndExit("ERR stack underflow");
                }
                BigInt b = stack.back(); stack.pop_back();
                BigInt a = stack.back(); stack.pop_back();
                stack.push_back(BigInt(a == b ? 1 : 0));
                pc++;
                break;
            }
                
            case Instruction::DUP: {
                if (stack.size() < 1) {
                    printErrorAndExit("ERR stack underflow");
                }
                stack.push_back(stack.back());
                pc++;
                break;
            }
                
            case Instruction::SWAP: {
                if (stack.size() < 2) {
                    printErrorAndExit("ERR stack underflow");
                }
                std::swap(stack[stack.size()-1], stack[stack.size()-2]);
                pc++;
                break;
            }
                
            case Instruction::OVER: {
                if (stack.size() < 2) {
                    printErrorAndExit("ERR stack underflow");
                }
                stack.push_back(stack[stack.size()-2]);
                pc++;
                break;
            }
                
            case Instruction::DROP: {
                if (stack.size() < 1) {
                    printErrorAndExit("ERR stack underflow");
                }
                stack.pop_back();
                pc++;
                break;
            }
                
            case Instruction::PRINT: {
                if (stack.size() < 1) {
                    printErrorAndExit("ERR stack underflow");
                }
                std::cout << stack.back() << std::endl;
                stack.pop_back();
                pc++;
                break;
            }
                
            case Instruction::JMP: {
                pc = label_to_index[inst.label];
                break;
            }
                
            case Instruction::JZ: {
                if (stack.size() < 1) {
                    printErrorAndExit("ERR stack underflow");
                }
                BigInt top = stack.back(); stack.pop_back();
                if (top.isZero()) {
                    pc = label_to_index[inst.label];
                } else {
                    pc++;
                }
                break;
            }
                
            case Instruction::CALL: {
                if (call_stack.size() >= MAX_CALL_DEPTH) {
                    printErrorAndExit("ERR call depth");
                }
                call_stack.push_back(pc + 1); // return to next instruction
                pc = label_to_index[inst.label];
                break;
            }
                
            case Instruction::RET: {
                if (call_stack.empty()) {
                    printErrorAndExit("ERR return without call");
                }
                pc = call_stack.back();
                call_stack.pop_back();
                break;
            }
                
            case Instruction::HALT: {
                exit(0);
            }
        }
    }
    
    return 0;
}
