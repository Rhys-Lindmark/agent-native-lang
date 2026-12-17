#include <iostream>
#include <string>
#include <vector>
#include <cstdint>
#include <limits>

using namespace std;

bool parse_base(const string& s, int& base) {
    if (s.empty()) return false;
    if (s.size() > 1 && s[0] == '0') return false;
    for (char c : s) {
        if (c < '0' || c > '9') return false;
    }
    // parse
    long long val = 0;
    for (char c : s) {
        val = val * 10 + (c - '0');
        if (val > 100) return false; // quick bound
    }
    if (val < 2 || val > 36) return false;
    base = (int)val;
    return true;
}

int digit_value(char c) {
    if (c >= '0' && c <= '9') return c - '0';
    if (c >= 'a' && c <= 'z') return c - 'a' + 10;
    if (c >= 'A' && c <= 'Z') return c - 'A' + 10;
    return -1;
}

string to_base(uint64_t v, int base) {
    if (v == 0) return "0";
    string out;
    while (v > 0) {
        int d = (int)(v % base);
        out.push_back(d < 10 ? ('0' + d) : ('a' + d - 10));
        v /= base;
    }
    // reverse
    for (size_t i = 0, j = out.size() - 1; i < j; ++i, --j) {
        swap(out[i], out[j]);
    }
    return out;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    string line;
    const uint64_t LIMIT = numeric_limits<uint64_t>::max();
    while (getline(cin, line)) {
        // tokenize by single spaces - exactly 3 tokens required
        vector<string> tokens;
        {
            size_t i = 0, n = line.size();
            bool ok = true;
            while (i < n) {
                size_t j = i;
                while (j < n && line[j] != ' ') ++j;
                tokens.push_back(line.substr(i, j - i));
                if (j < n) {
                    // next must not be space (single space separator)
                    if (j + 1 <= n && (j + 1 == n || line[j+1] == ' ')) {
                        // trailing space or double space
                        ok = false;
                        break;
                    }
                    i = j + 1;
                } else {
                    i = j;
                }
            }
            if (!ok || tokens.size() != 3) {
                cout << "ERR\n";
                continue;
            }
            // also check no empty tokens
            bool emptyTok = false;
            for (auto& t : tokens) if (t.empty()) emptyTok = true;
            if (emptyTok) { cout << "ERR\n"; continue; }
        }
        int F, T;
        if (!parse_base(tokens[0], F)) { cout << "ERR\n"; continue; }
        if (!parse_base(tokens[1], T)) { cout << "ERR\n"; continue; }
        const string& D = tokens[2];
        // validate digits
        bool valid = true;
        for (char c : D) {
            int dv = digit_value(c);
            if (dv < 0 || dv >= F) { valid = false; break; }
        }
        if (!valid) { cout << "ERR\n"; continue; }
        // compute value with overflow check
        uint64_t value = 0;
        bool overflow = false;
        for (char c : D) {
            int dv = digit_value(c);
            // check value * F + dv >= 2^64
            // value * F overflow check: value > (LIMIT - dv) / F
            if (value > (LIMIT - (uint64_t)dv) / (uint64_t)F) {
                overflow = true;
                break;
            }
            value = value * (uint64_t)F + (uint64_t)dv;
        }
        if (overflow) { cout << "OVERFLOW\n"; continue; }
        cout << to_base(value, T) << "\n";
    }
    return 0;
}
