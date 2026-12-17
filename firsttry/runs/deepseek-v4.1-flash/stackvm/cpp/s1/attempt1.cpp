#include <iostream>
#include <string>
#include <vector>
#include <unordered_map>
#include <unordered_set>
#include <cctype>
#include <cstdint>

// Simple big integer implementation (sign + magnitude in base 1e9)
struct BigInt {
    bool neg = false;
    std::vector<uint32_t> mag; // little-endian, base 1e9, no leading zeros (empty = 0)

    static const uint32_t BASE = 1000000000u;

    BigInt() {}

    void normalize() {
        while (!mag.empty() && mag.back() == 0) mag.pop_back();
        if (mag.empty()) neg = false;
    }

    static BigInt fromString(const std::string& s, bool& ok) {
        ok = false;
        BigInt r;
        size_t i = 0;
        bool negative = false;
        if (i < s.size() && (s[i] == '-' || s[i] == '+')) {
            negative = (s[i] == '-');
            i++;
        }
        if (i >= s.size()) return r;
        for (size_t j = i; j < s.size(); j++) {
            if (!isdigit((unsigned char)s[j])) return r;
        }
        // parse
        std::vector<uint32_t> digits;
        for (size_t j = s.size(); j > i; ) {
            size_t start = (j >= i + 9) ? j - 9 : i;
            uint32_t v = 0;
            for (size_t k = start; k < j; k++) v = v * 10 + (s[k] - '0');
            digits.push_back(v);
            j = start;
        }
        r.mag = digits;
        r.neg = negative;
        r.normalize();
        ok = true;
        return r;
    }

    int cmpAbs(const BigInt& o) const {
        if (mag.size() != o.mag.size()) return mag.size() < o.mag.size() ? -1 : 1;
        for (size_t i = mag.size(); i-- > 0; ) {
            if (mag[i] != o.mag[i]) return mag[i] < o.mag[i] ? -1 : 1;
        }
        return 0;
    }

    static BigInt addAbs(const BigInt& a, const BigInt& b) {
        BigInt r;
        size_t n = std::max(a.mag.size(), b.mag.size());
        r.mag.resize(n + 1, 0);
        uint64_t carry = 0;
        for (size_t i = 0; i < n; i++) {
            uint64_t s = carry;
            if (i < a.mag.size()) s += a.mag[i];
            if (i < b.mag.size()) s += b.mag[i];
            r.mag[i] = (uint32_t)(s % BASE);
            carry = s / BASE;
        }
        r.mag[n] = (uint32_t)carry;
        r.normalize();
        return r;
    }

    // requires |a| >= |b|
    static BigInt subAbs(const BigInt& a, const BigInt& b) {
        BigInt r;
        r.mag.resize(a.mag.size(), 0);
        int64_t borrow = 0;
        for (size_t i = 0; i < a.mag.size(); i++) {
            int64_t s = (int64_t)a.mag[i] - borrow - (i < b.mag.size() ? (int64_t)b.mag[i] : 0);
            if (s < 0) { s += BASE; borrow = 1; } else borrow = 0;
            r.mag[i] = (uint32_t)s;
        }
        r.normalize();
        return r;
    }

    static BigInt add(const BigInt& a, const BigInt& b) {
        if (a.neg == b.neg) {
            BigInt r = addAbs(a, b);
            r.neg = a.neg;
            r.normalize();
            return r;
        }
        int c = a.cmpAbs(b);
        if (c == 0) return BigInt();
        if (c > 0) {
            BigInt r = subAbs(a, b);
            r.neg = a.neg;
            r.normalize();
            return r;
        } else {
            BigInt r = subAbs(b, a);
            r.neg = b.neg;
            r.normalize();
            return r;
        }
    }

    static BigInt sub(const BigInt& a, const BigInt& b) {
        BigInt nb = b;
        if (!(nb.mag.empty())) nb.neg = !nb.neg;
        return add(a, nb);
    }

    static BigInt mul(const BigInt& a, const BigInt& b) {
        BigInt r;
        if (a.mag.empty() || b.mag.empty()) return r;
        r.mag.assign(a.mag.size() + b.mag.size(), 0);
        for (size_t i = 0; i < a.mag.size(); i++) {
            uint64_t carry = 0;
            for (size_t j = 0; j < b.mag.size(); j++) {
                uint64_t cur = (uint64_t)r.mag[i + j] + (uint64_t)a.mag[i] * b.mag[j] + carry;
                r.mag[i + j] = (uint32_t)(cur % BASE);
                carry = cur / BASE;
            }
            size_t k = i + b.mag.size();
            while (carry) {
                uint64_t cur = (uint64_t)r.mag[k] + carry;
                r.mag[k] = (uint32_t)(cur % BASE);
                carry = cur / BASE;
                k++;
            }
        }
        r.neg = a.neg != b.neg;
        r.normalize();
        return r;
    }

    // divide by small uint32 (1..1e9-1), returns quotient, remainder in rem
    BigInt divSmall(uint32_t d, uint32_t& rem) const {
        BigInt q;
        q.mag.resize(mag.size(), 0);
        uint64_t cur = 0;
        for (size_t i = mag.size(); i-- > 0; ) {
            cur = cur * BASE + mag[i];
            q.mag[i] = (uint32_t)(cur / d);
            cur = cur % d;
        }
        rem = (uint32_t)cur;
        q.neg = neg;
        q.normalize();
        return q;
    }

    // divide with truncation toward zero; remainder has sign of a
    static void divmod(const BigInt& a, const BigInt& b, BigInt& q, BigInt& r) {
        // b != 0
        if (a.mag.empty()) { q = BigInt(); r = BigInt(); return; }
        if (b.mag.size() == 1) {
            uint32_t rem;
            q = a.divSmall(b.mag[0], rem);
            r.mag = {rem};
            r.neg = a.neg;
            r.normalize();
            return;
        }
        // general long division: binary search per digit using base
        // We'll implement schoolbook long division producing quotient digits
        // Simpler: repeated subtraction using binary search on digit
        // Since base is huge, use algorithm: process from most significant
        BigInt qq;
        qq.neg = a.neg != b.neg;
        BigInt rem;
        rem.neg = false;
        // We'll build quotient by iterating digits from most significant
        // For each digit position, we need to determine quotient digit
        // Use binary search on [0, BASE-1]
        // But easier: use division by b using repeated subtraction with shifting
        // Let's do: rem starts 0; for each digit of a from high to low:
        //   rem = rem * BASE + digit
        //   find qdigit in [0,BASE-1] s.t. qdigit*|b| <= rem < (qdigit+1)*|b|
        // This requires big multiplication by small and comparison.
        // Implement helper.
        qq.mag.assign(a.mag.size(), 0);
        for (size_t i = a.mag.size(); i-- > 0; ) {
            // rem = rem * BASE + a.mag[i]
            if (rem.mag.empty()) {
                if (a.mag[i] != 0) { rem.mag.push_back(a.mag[i]); }
            } else {
                rem.mag.insert(rem.mag.begin(), a.mag[i]);
            }
            rem.normalize();
            // binary search qdigit
            uint32_t lo = 0, hi = BASE - 1, best = 0;
            while (lo <= hi) {
                uint32_t mid = lo + (hi - lo) / 2;
                BigInt prod = mulSmallAbs(b, mid);
                int c = prod.cmpAbs(rem);
                if (c <= 0) { best = mid; if (mid == BASE - 1) break; lo = mid + 1; }
                else { if (mid == 0) break; hi = mid - 1; }
            }
            qq.mag[i] = best;
            if (best != 0) {
                BigInt prod = mulSmallAbs(b, best);
                rem = subAbs(rem, prod);
            }
        }
        qq.normalize();
        q = qq;
        r = rem;
        r.neg = a.neg;
        r.normalize();
        // fix sign of q: truncation toward zero
        // qq already has correct sign (a.neg != b.neg)
    }

    static BigInt mulSmallAbs(const BigInt& a, uint32_t m) {
        BigInt r;
        if (m == 0 || a.mag.empty()) return r;
        r.mag.resize(a.mag.size() + 1, 0);
        uint64_t carry = 0;
        for (size_t i = 0; i < a.mag.size(); i++) {
            uint64_t cur = (uint64_t)a.mag[i] * m + carry;
            r.mag[i] = (uint32_t)(cur % BASE);
            carry = cur / BASE;
        }
        r.mag[a.mag.size()] = (uint32_t)carry;
        r.neg = false;
        r.normalize();
        return r;
    }

    std::string toString() const {
        if (mag.empty()) return "0";
        std::string s;
        if (neg) s += '-';
        s += std::to_string(mag.back());
        for (size_t i = mag.size() - 1; i-- > 0; ) {
            std::string part = std::to_string(mag[i]);
            s += std::string(9 - part.size(), '0') + part;
        }
        return s;
    }
};

struct Instr {
    std::string op;
    std::string arg; // label or number string
    BigInt num;
    bool hasNum = false;
    int labelIdx = -1;
};

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);

    std::vector<std::string> lines;
    std::string line;
    while (std::getline(std::cin, line)) lines.push_back(line);

    // Parse lines: strip comments, trim, skip empty
    struct ParsedLine { std::string text; };
    std::vector<std::string> parsed;
    for (auto& l : lines) {
        size_t hash = l.find('#');
        std::string s = (hash == std::string::npos) ? l : l.substr(0, hash);
        // trim
        size_t a = 0, b = s.size();
        while (a < b && isspace((unsigned char)s[a])) a++;
        while (b > a && isspace((unsigned char)s[b-1])) b--;
        if (a == b) continue;
        parsed.push_back(s.substr(a, b - a));
    }

    // First pass: identify labels vs instructions
    std::unordered_map<std::string, int> labelMap;
    std::vector<std::pair<std::string, int>> labelDefs; // name -> instruction index
    std::vector<std::string> instrTexts;
    std::vector<int> instrLineIdx;

    auto isLabelLine = [](const std::string& s, std::string& name) -> bool {
        if (s.empty()) return false;
        if (!(isalpha((unsigned char)s[0]) || s[0] == '_')) return false;
        size_t i = 1;
        while (i < s.size() && (isalnum((unsigned char)s[i]) || s[i] == '_')) i++;
        if (i >= s.size() || s[i] != ':') return false;
        if (i + 1 != s.size()) return false;
        name = s.substr(0, i);
        return true;
    };

    for (auto& s : parsed) {
        std::string name;
        if (isLabelLine(s, name)) {
            labelDefs.push_back({name, (int)instrTexts.size()});
        } else {
            instrTexts.push_back(s);
        }
    }

    // Check duplicate labels
    {
        std::unordered_set<std::string> seen;
        for (auto& ld : labelDefs) {
            if (!seen.insert(ld.first).second) {
                std::cout << "ERR duplicate label\n";
                return 0;
            }
        }
        for (auto& ld : labelDefs) labelMap[ld.first] = ld.second;
    }

    // Parse instructions
    std::vector<Instr> instrs;
    instrs.reserve(instrTexts.size());
    bool badInstr = false;
    for (auto& s : instrTexts) {
        // split by whitespace
        std::vector<std::string> parts;
        {
            size_t i = 0;
            while (i < s.size()) {
                while (i < s.size() && isspace((unsigned char)s[i])) i++;
                if (i >= s.size()) break;
                size_t j = i;
                while (j < s.size() && !isspace((unsigned char)s[j])) j++;
                parts.push_back(s.substr(i, j - i));
                i = j;
            }
        }
        Instr ins;
        if (parts.empty()) { badInstr = true; break; }
        ins.op = parts[0];
        const std::string& op = ins.op;
        auto needArgs = [&](size_t n) -> bool { return parts.size() == n + 1; };

        if (op == "push") {
            if (!needArgs(1)) { badInstr = true; break; }
            bool ok;
            BigInt v = BigInt::fromString(parts[1], ok);
            if (!ok) { badInstr = true; break; }
            ins.num = v;
            ins.hasNum = true;
        } else if (op == "add" || op == "sub" || op == "mul" || op == "div" || op == "mod" ||
                   op == "lt" || op == "eq" || op == "dup" || op == "swap" || op == "over" ||
                   op == "drop" || op == "print" || op == "ret" || op == "halt") {
            if (!needArgs(0)) { badInstr = true; break; }
        } else if (op == "jmp" || op == "jz" || op == "call") {
            if (!needArgs(1)) { badInstr = true; break; }
            ins.arg = parts[1];
        } else {
            badInstr = true;
            break;
        }
        instrs.push_back(std::move(ins));
    }

    if (badInstr) {
        std::cout << "ERR bad instruction\n";
        return 0;
    }

    // Resolve labels
    for (auto& ins : instrs) {
        if (ins.op == "jmp" || ins.op == "jz" || ins.op == "call") {
            auto it = labelMap.find(ins.arg);
            if (it == labelMap.end()) {
                std::cout << "ERR unknown label\n";
                return 0;
            }
            ins.labelIdx = it->second;
        }
    }

    // Execute
    std::vector<BigInt> stack;
    std::vector<int> callStack;
    int pc = 0;
    long long steps = 0;
    const int N = (int)instrs.size();

    auto fail = [&](const char* msg) {
        std::cout << msg << "\n";
    };

    while (true) {
        if (pc < 0 || pc >= N) break;
        if (steps >= 100000) {
            fail("ERR step limit");
            return 0;
        }
        steps++;
        Instr& ins = instrs[pc];
        const std::string& op = ins.op;

        auto pop = [&]() -> BigInt {
            BigInt v = std::move(stack.back());
            stack.pop_back();
            return v;
        };

        if (op == "push") {
            stack.push_back(ins.num);
            pc++;
        } else if (op == "add" || op == "sub" || op == "mul" || op == "div" || op == "mod" ||
                   op == "lt" || op == "eq") {
            if (stack.size() < 2) { fail("ERR stack underflow"); return 0; }
            BigInt b = pop();
            BigInt a = pop();
            BigInt r;
            if (op == "add") r = BigInt::add(a, b);
            else if (op == "sub") r = BigInt::sub(a, b);
            else if (op == "mul") r = BigInt::mul(a, b);
            else if (op == "div" || op == "mod") {
                if (b.mag.empty()) { fail("ERR division by zero"); return 0; }
                BigInt q, rem;
                BigInt::divmod(a, b, q, rem);
                r = (op == "div") ? q : rem;
            } else if (op == "lt") {
                int c;
                if (a.neg != b.neg) c = a.neg ? -1 : 1;
                else {
                    c = a.cmpAbs(b);
                    if (a.neg) c = -c;
                }
                r.mag = { (uint32_t)(c < 0 ? 1 : 0) };
                r.neg = false;
            } else if (op == "eq") {
                bool eq;
                if (a.neg != b.neg) eq = false;
                else if (a.mag.empty() && b.mag.empty()) eq = true;
                else eq = (a.cmpAbs(b) == 0);
                r.mag = { (uint32_t)(eq ? 1 : 0) };
                r.neg = false;
            }
            stack.push_back(std::move(r));
            pc++;
        } else if (op == "dup") {
            if (stack.empty()) { fail("ERR stack underflow"); return 0; }
            stack.push_back(stack.back());
            pc++;
        } else if (op == "swap") {
            if (stack.size() < 2) { fail("ERR stack underflow"); return 0; }
            std::swap(stack[stack.size()-1], stack[stack.size()-2]);
            pc++;
        } else if (op == "over") {
            if (stack.size() < 2) { fail("ERR stack underflow"); return 0; }
            stack.push_back(stack[stack.size()-2]);
            pc++;
        } else if (op == "drop") {
            if (stack.empty()) { fail("ERR stack underflow"); return 0; }
            stack.pop_back();
            pc++;
        } else if (op == "print") {
            if (stack.empty()) { fail("ERR stack underflow"); return 0; }
            BigInt v = pop();
            std::cout << v.toString() << "\n";
            pc++;
        } else if (op == "jmp") {
            pc = ins.labelIdx;
        } else if (op == "jz") {
            if (stack.empty()) { fail("ERR stack underflow"); return 0; }
            BigInt v = pop();
            if (v.mag.empty()) pc = ins.labelIdx;
            else pc++;
        } else if (op == "call") {
            if ((int)callStack.size() >= 1000) { fail("ERR call depth"); return 0; }
            callStack.push_back(pc + 1);
            pc = ins.labelIdx;
        } else if (op == "ret") {
            if (callStack.empty()) { fail("ERR return without call"); return 0; }
            pc = callStack.back();
            callStack.pop_back();
        } else if (op == "halt") {
            break;
        } else {
            // shouldn't happen
            break;
        }
    }

    return 0;
}
