#include <iostream>
#include <string>
#include <vector>
#include <unordered_map>
#include <cctype>
#include <cstdlib>
#include <climits>
#include <algorithm>

using namespace std;

// Big integer using base 10^9
struct BigInt {
    vector<int> d; // little-endian, base 1e9
    int sign;      // 1 or -1 (0 represented as sign=1, d empty or {0})

    BigInt() : sign(1) {}
    BigInt(long long v) { *this = fromLL(v); }

    static const int BASE = 1000000000;

    static BigInt fromLL(long long v) {
        BigInt r;
        if (v == 0) { r.d.push_back(0); r.sign = 1; return r; }
        r.sign = v < 0 ? -1 : 1;
        unsigned long long uv = v < 0 ? (unsigned long long)(-(v+1)) + 1 : (unsigned long long)v;
        while (uv) { r.d.push_back((int)(uv % BASE)); uv /= BASE; }
        return r;
    }

    void trim() {
        while (d.size() > 1 && d.back() == 0) d.pop_back();
        if (d.empty()) { d.push_back(0); sign = 1; }
        if (d.size() == 1 && d[0] == 0) sign = 1;
    }

    bool isZero() const { return d.size() == 1 && d[0] == 0; }

    static int cmpAbs(const BigInt& a, const BigInt& b) {
        if (a.d.size() != b.d.size()) return a.d.size() < b.d.size() ? -1 : 1;
        for (int i = (int)a.d.size()-1; i >= 0; i--) {
            if (a.d[i] != b.d[i]) return a.d[i] < b.d[i] ? -1 : 1;
        }
        return 0;
    }

    static BigInt addAbs(const BigInt& a, const BigInt& b) {
        BigInt r;
        int carry = 0;
        size_t n = max(a.d.size(), b.d.size());
        r.d.resize(n);
        for (size_t i = 0; i < n; i++) {
            long long s = carry;
            if (i < a.d.size()) s += a.d[i];
            if (i < b.d.size()) s += b.d[i];
            r.d[i] = (int)(s % BASE);
            carry = (int)(s / BASE);
        }
        if (carry) r.d.push_back(carry);
        return r;
    }

    // a >= b required
    static BigInt subAbs(const BigInt& a, const BigInt& b) {
        BigInt r;
        r.d.resize(a.d.size());
        int borrow = 0;
        for (size_t i = 0; i < a.d.size(); i++) {
            long long s = (long long)a.d[i] - borrow - (i < b.d.size() ? b.d[i] : 0);
            if (s < 0) { s += BASE; borrow = 1; } else borrow = 0;
            r.d[i] = (int)s;
        }
        r.trim();
        return r;
    }

    friend BigInt operator+(const BigInt& a, const BigInt& b) {
        if (a.sign == b.sign) {
            BigInt r = addAbs(a, b);
            r.sign = a.sign;
            r.trim();
            return r;
        }
        int c = cmpAbs(a, b);
        if (c == 0) return BigInt(0);
        BigInt r;
        if (c > 0) { r = subAbs(a, b); r.sign = a.sign; }
        else { r = subAbs(b, a); r.sign = b.sign; }
        r.trim();
        return r;
    }

    friend BigInt operator-(const BigInt& a, const BigInt& b) {
        BigInt nb = b; nb.sign = -nb.sign;
        return a + nb;
    }

    friend BigInt operator*(const BigInt& a, const BigInt& b) {
        if (a.isZero() || b.isZero()) return BigInt(0);
        BigInt r;
        r.d.assign(a.d.size() + b.d.size(), 0);
        for (size_t i = 0; i < a.d.size(); i++) {
            long long carry = 0;
            for (size_t j = 0; j < b.d.size() || carry; j++) {
                long long cur = r.d[i+j] + carry;
                if (j < b.d.size()) cur += (long long)a.d[i] * b.d[j];
                r.d[i+j] = (int)(cur % BASE);
                carry = cur / BASE;
            }
        }
        r.sign = a.sign * b.sign;
        r.trim();
        return r;
    }

    // truncated division: quotient toward zero, remainder has sign of a
    static void divmod(const BigInt& a, const BigInt& b, BigInt& q, BigInt& r) {
        // assume b != 0
        if (a.isZero()) { q = BigInt(0); r = BigInt(0); return; }
        BigInt aa = a; aa.sign = 1;
        BigInt bb = b; bb.sign = 1;
        // long division
        BigInt quot;
        quot.d.assign(aa.d.size(), 0);
        BigInt rem(0);
        for (int i = (int)aa.d.size()-1; i >= 0; i--) {
            // rem = rem * BASE + aa.d[i]
            // shift rem up by one digit
            if (!(rem.d.size()==1 && rem.d[0]==0)) rem.d.insert(rem.d.begin(), 0);
            else { rem.d[0] = 0; }
            // Actually easier: multiply by BASE
            // rem = rem * BASE + aa.d[i]
            // Let's do it properly:
            rem = rem; // placeholder
            // redo:
            // rem digits shift
            // (we already inserted 0 at front which multiplies by BASE, then add)
            // but insert at begin is O(n); fine
            // Wait, we inserted 0 at begin meaning rem = rem*BASE. Then add aa.d[i].
            // But if rem was zero vector {0}, inserting 0 -> {0,0}, then add -> {aa.d[i],0}? messy.
            // Let's just rebuild:
            // Undo: simpler approach:
            // rem = rem * BASE + aa.d[i]
            // We'll implement mulAddSmall
            // Actually let's just do it directly:
            // (re-doing)
            // Reset: we'll recompute
            // I'll restructure below.
            // For now:
            // (placeholder)
            // -- do it cleanly:
            // rem = rem * BASE + aa.d[i]
            // multiply rem by BASE: shift digits up
            // then add aa.d[i] to digit 0
            // Let's do that:
            // (we already did insert, but that's not quite right if rem was {0})
            // Let's just redo cleanly:
            // (this comment block is placeholder)
            // -- actual:
            // We'll break out and do a cleaner loop below.
            break;
        }
        // Cleaner long division:
        quot.d.assign(aa.d.size(), 0);
        rem = BigInt(0);
        for (int i = (int)aa.d.size()-1; i >= 0; i--) {
            // rem = rem * BASE + aa.d[i]
            // multiply rem by BASE: insert 0 at front
            if (!(rem.d.size()==1 && rem.d[0]==0)) {
                rem.d.insert(rem.d.begin(), 0);
            }
            // add aa.d[i] to rem.d[0]
            long long carry = aa.d[i];
            for (size_t k = 0; k < rem.d.size() && carry; k++) {
                long long s = rem.d[k] + carry;
                rem.d[k] = (int)(s % BASE);
                carry = s / BASE;
            }
            if (carry) rem.d.push_back((int)carry);
            rem.trim();
            // find digit: binary search 0..BASE-1 such that bb * digit <= rem
            int lo = 0, hi = BASE - 1, best = 0;
            while (lo <= hi) {
                int mid = lo + (hi - lo) / 2;
                BigInt t = bb * BigInt(mid);
                if (cmpAbs(t, rem) <= 0) { best = mid; lo = mid + 1; }
                else hi = mid - 1;
            }
            quot.d[i] = best;
            if (best) {
                BigInt t = bb * BigInt(best);
                rem = rem - t;
            }
        }
        quot.trim();
        rem.trim();
        q = quot; q.sign = a.sign * b.sign;
        if (q.isZero()) q.sign = 1;
        r = rem; r.sign = a.sign;
        if (r.isZero()) r.sign = 1;
    }

    friend BigInt operator/(const BigInt& a, const BigInt& b) {
        BigInt q, r;
        divmod(a, b, q, r);
        return q;
    }
    friend BigInt operator%(const BigInt& a, const BigInt& b) {
        BigInt q, r;
        divmod(a, b, q, r);
        return r;
    }

    friend bool operator<(const BigInt& a, const BigInt& b) {
        if (a.sign != b.sign) return a.sign < b.sign;
        int c = cmpAbs(a, b);
        return a.sign > 0 ? c < 0 : c > 0;
    }
    friend bool operator==(const BigInt& a, const BigInt& b) {
        if (a.sign != b.sign) return false;
        return cmpAbs(a, b) == 0;
    }

    string toString() const {
        if (isZero()) return "0";
        string s;
        if (sign < 0) s += '-';
        s += to_string(d.back());
        for (int i = (int)d.size()-2; i >= 0; i--) {
            string t = to_string(d[i]);
            s += string(9 - t.size(), '0') + t;
        }
        return s;
    }
};

struct Instr {
    string op;
    string arg; // for push: number string; for jumps: label
};

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    vector<string> lines;
    string line;
    while (getline(cin, line)) lines.push_back(line);

    // Lex: strip comments and whitespace, skip empty
    vector<string> clean;
    for (auto& l : lines) {
        size_t h = l.find('#');
        if (h != string::npos) l = l.substr(0, h);
        // trim
        size_t a = 0, b = l.size();
        while (a < b && isspace((unsigned char)l[a])) a++;
        while (b > a && isspace((unsigned char)l[b-1])) b--;
        string t = l.substr(a, b - a);
        if (!t.empty()) clean.push_back(t);
    }

    // Parse into labels and instructions
    unordered_map<string, int> labelMap;
    vector<Instr> program;
    bool dupLabel = false;
    // We need to detect duplicate labels first (before other errors)
    // But also need to parse instructions to know which are labels.
    // Labels: line ends with ':' and matches name pattern.
    // We'll do two passes: first collect labels (detect dups), then parse instructions.

    // First pass: identify labels
    vector<pair<int,string>> labelDefs; // not needed beyond dup check
    for (auto& t : clean) {
        // check if label: name followed by ':' and nothing else
        if (t.back() == ':') {
            string name = t.substr(0, t.size()-1);
            // validate name: letter or underscore, then letters/digits/underscores
            bool ok = !name.empty();
            if (ok) {
                if (!(isalpha((unsigned char)name[0]) || name[0] == '_')) ok = false;
                for (size_t i = 1; ok && i < name.size(); i++) {
                    if (!(isalnum((unsigned char)name[i]) || name[i] == '_')) ok = false;
                }
            }
            if (ok) {
                if (labelMap.count(name)) dupLabel = true;
                else labelMap[name] = -1; // placeholder
            }
        }
    }

    if (dupLabel) {
        cout << "ERR duplicate label\n";
        return 0;
    }

    // Second pass: parse instructions, resolve labels
    // We need label positions in instruction index
    // Labels point to next instruction
    // We'll iterate clean lines, building program and recording label->instr index
    for (auto& t : clean) {
        if (t.back() == ':') {
            string name = t.substr(0, t.size()-1);
            bool ok = !name.empty();
            if (ok) {
                if (!(isalpha((unsigned char)name[0]) || name[0] == '_')) ok = false;
                for (size_t i = 1; ok && i < name.size(); i++) {
                    if (!(isalnum((unsigned char)name[i]) || name[i] == '_')) ok = false;
                }
            }
            if (ok) {
                labelMap[name] = (int)program.size();
                continue;
            }
            // else: not a valid label, treat as instruction -> bad instruction
        }
        // parse instruction
        // split by whitespace
        vector<string> parts;
        {
            size_t i = 0;
            while (i < t.size()) {
                while (i < t.size() && isspace((unsigned char)t[i])) i++;
                if (i >= t.size()) break;
                size_t j = i;
                while (j < t.size() && !isspace((unsigned char)t[j])) j++;
                parts.push_back(t.substr(i, j - i));
                i = j;
            }
        }
        Instr ins;
        ins.op = parts[0];
        if (parts.size() > 1) ins.arg = parts[1];
        // store all parts count for validation
        // We'll validate later, but need to store enough info.
        // Let's store full parts in a parallel structure? Or validate now.
        // Validation order: bad instruction before unknown label.
        // We'll validate per instruction now but defer unknown label check.
        // Actually spec: "on the first problem print only that error (checked in this order for the whole program): ERR duplicate label, then, scanning instructions in order, ERR bad instruction or ERR unknown label"
        // So we scan instructions in order, and for each instruction check bad instruction first, then unknown label. If any bad instruction anywhere, that takes precedence over any unknown label? No: "then, scanning instructions in order, ERR bad instruction ... or ERR unknown label" - I think it means for each instruction in order, check if it's bad; if so report bad instruction. Otherwise check unknown label. The first error encountered in this scan is reported.
        // So we need to validate in order: for each instruction, check bad instruction (opcode, operand count, push integer), if bad -> report. Else if jump/call, check label defined; if not -> report unknown label.
        // But we need to know all labels first (done above).
        // So we can validate now in order.
        // But we also need to build program for execution. If error, we print and exit.
        // We'll do validation in a separate loop after building program? Or during building.
        // Let's build program first, then validate in order.
        // But push operand validity: need to check it's an integer. We'll check during validation.
        // For now just store parts count and arg.
        // We'll store parts count in a parallel vector.
        // Simpler: store the full parts vector in Instr.
        // Let's add a field.
        // I'll just re-parse during validation. Or store parts.
        // Let's store parts count and arg.
        // Actually let's just validate now and if error, print and exit. But we need to continue scanning for later errors? No, first error wins. So we can validate in order and exit on first error. But we need labels already collected (done). So we can validate now as we build.
        // However, we also need to know if a label is defined later? No, labels are collected in first pass, so all labels known.
        // So we can validate now.
        // But careful: we need to check bad instruction before unknown label for the same instruction? Yes.
        // Let's validate:
        string& op = ins.op;
        int nargs = (int)parts.size() - 1;
        bool bad = false;
        if (op == "push") {
            if (nargs != 1) bad = true;
            else {
                // check integer
                string& s = ins.arg;
                if (s.empty()) bad = true;
                else {
                    size_t i = 0;
                    if (s[0] == '-') i = 1;
                    if (i >= s.size()) bad = true;
                    else {
                        for (; i < s.size(); i++) {
                            if (!isdigit((unsigned char)s[i])) { bad = true; break; }
                        }
                    }
                }
            }
        } else if (op == "add" || op == "sub" || op == "mul" || op == "div" || op == "mod" ||
                   op == "lt" || op == "eq" || op == "dup" || op == "swap" || op == "over" ||
                   op == "drop" || op == "print" || op == "ret" || op == "halt") {
            if (nargs != 0) bad = true;
        } else if (op == "jmp" || op == "jz" || op == "call") {
            if (nargs != 1) bad = true;
        } else {
            bad = true;
        }
        if (bad) {
            cout << "ERR bad instruction\n";
            return 0;
        }
        // check unknown label
        if (op == "jmp" || op == "jz" || op == "call") {
            if (!labelMap.count(ins.arg)) {
                cout << "ERR unknown label\n";
                return 0;
            }
        }
        program.push_back(ins);
    }

    // Execute
    vector<BigInt> stack;
    vector<int> callStack;
    int pc = 0;
    long long steps = 0;
    bool halted = false;
    string runtimeErr;

    auto pushVal = [&](const BigInt& v) { stack.push_back(v); };
    auto popVal = [&]() -> BigInt {
        BigInt v = stack.back();
        stack.pop_back();
        return v;
    };

    while (pc < (int)program.size() && !halted) {
        if (steps >= 100000) {
            runtimeErr = "ERR step limit";
            break;
        }
        steps++;
        Instr& ins = program[pc];
        string& op = ins.op;
        if (op == "push") {
            // parse integer
            string& s = ins.arg;
            BigInt v;
            bool neg = false;
            size_t i = 0;
            if (s[0] == '-') { neg = true; i = 1; }
            // build from decimal string
            // We'll accumulate using BigInt * 10 + digit
            v = BigInt(0);
            for (; i < s.size(); i++) {
                v = v * BigInt(10) + BigInt(s[i] - '0');
            }
            if (neg) v.sign = -v.sign;
            if (v.isZero()) v.sign = 1;
            pushVal(v);
            pc++;
        } else if (op == "add" || op == "sub" || op == "mul" || op == "div" || op == "mod" ||
                   op == "lt" || op == "eq") {
            if (stack.size() < 2) { runtimeErr = "ERR stack underflow"; break; }
            BigInt b = popVal();
            BigInt a = popVal();
            BigInt r;
            if (op == "add") r = a + b;
            else if (op == "sub") r = a - b;
            else if (op == "mul") r = a * b;
            else if (op == "div") {
                if (b.isZero()) { runtimeErr = "ERR division by zero"; break; }
                r = a / b;
            } else if (op == "mod") {
                if (b.isZero()) { runtimeErr = "ERR division by zero"; break; }
                r = a % b;
            } else if (op == "lt") {
                r = BigInt(a < b ? 1 : 0);
            } else if (op == "eq") {
                r = BigInt(a == b ? 1 : 0);
            }
            pushVal(r);
            pc++;
        } else if (op == "dup") {
            if (stack.empty()) { runtimeErr = "ERR stack underflow"; break; }
            pushVal(stack.back());
            pc++;
        } else if (op == "swap") {
            if (stack.size() < 2) { runtimeErr = "ERR stack underflow"; break; }
            swap(stack[stack.size()-1], stack[stack.size()-2]);
            pc++;
        } else if (op == "over") {
            if (stack.size() < 2) { runtimeErr = "ERR stack underflow"; break; }
            pushVal(stack[stack.size()-2]);
            pc++;
        } else if (op == "drop") {
            if (stack.empty()) { runtimeErr = "ERR stack underflow"; break; }
            stack.pop_back();
            pc++;
        } else if (op == "print") {
            if (stack.empty()) { runtimeErr = "ERR stack underflow"; break; }
            BigInt v = popVal();
            cout << v.toString() << "\n";
            pc++;
        } else if (op == "jmp") {
            pc = labelMap[ins.arg];
        } else if (op == "jz") {
            if (stack.empty()) { runtimeErr = "ERR stack underflow"; break; }
            BigInt v = popVal();
            if (v.isZero()) pc = labelMap[ins.arg];
            else pc++;
        } else if (op == "call") {
            if (callStack.size() >= 1000) { runtimeErr = "ERR call depth"; break; }
            callStack.push_back(pc + 1);
            pc = labelMap[ins.arg];
        } else if (op == "ret") {
            if (callStack.empty()) { runtimeErr = "ERR return without call"; break; }
            pc = callStack.back();
            callStack.pop_back();
        } else if (op == "halt") {
            halted = true;
        }
    }

    if (!runtimeErr.empty()) {
        cout << runtimeErr << "\n";
    }

    return 0;
}
