#include <iostream>
#include <string>
#include <vector>
#include <cstdint>
#include <limits>

static bool parseBase(const std::string& s, int& base) {
    if (s.empty()) return false;
    if (s.size() > 1 && s[0] == '0') return false;
    for (char c : s) {
        if (c < '0' || c > '9') return false;
    }
    if (s.size() > 2) return false;
    int v = 0;
    for (char c : s) v = v * 10 + (c - '0');
    if (v < 2 || v > 36) return false;
    base = v;
    return true;
}

static int digitValue(char c) {
    if (c >= '0' && c <= '9') return c - '0';
    if (c >= 'a' && c <= 'z') return c - 'a' + 10;
    if (c >= 'A' && c <= 'Z') return c - 'A' + 10;
    return -1;
}

static std::string toBase(uint64_t v, int base) {
    if (v == 0) return "0";
    std::string out;
    while (v > 0) {
        int d = static_cast<int>(v % static_cast<uint64_t>(base));
        out.push_back(d < 10 ? static_cast<char>('0' + d) : static_cast<char>('a' + d - 10));
        v /= static_cast<uint64_t>(base);
    }
    std::string rev(out.rbegin(), out.rend());
    return rev;
}

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);

    std::string line;
    while (std::getline(std::cin, line)) {
        std::vector<std::string> tokens;
        std::string cur;
        bool ok = true;
        for (char c : line) {
            if (c == ' ') {
                tokens.push_back(cur);
                cur.clear();
            } else {
                cur.push_back(c);
            }
        }
        tokens.push_back(cur);

        if (tokens.size() != 3) {
            std::cout << "ERR\n";
            continue;
        }

        int F = 0, T = 0;
        if (!parseBase(tokens[0], F)) {
            std::cout << "ERR\n";
            continue;
        }
        if (!parseBase(tokens[1], T)) {
            std::cout << "ERR\n";
            continue;
        }

        const std::string& D = tokens[2];
        if (D.empty()) {
            std::cout << "ERR\n";
            continue;
        }

        bool digitErr = false;
        for (char c : D) {
            int dv = digitValue(c);
            if (dv < 0 || dv >= F) {
                digitErr = true;
                break;
            }
        }
        if (digitErr) {
            std::cout << "ERR\n";
            continue;
        }

        const uint64_t LIMIT = std::numeric_limits<uint64_t>::max();
        uint64_t value = 0;
        bool overflow = false;
        uint64_t uF = static_cast<uint64_t>(F);
        for (char c : D) {
            uint64_t dv = static_cast<uint64_t>(digitValue(c));
            if (value > (LIMIT - dv) / uF) {
                overflow = true;
                break;
            }
            value = value * uF + dv;
        }

        if (overflow) {
            std::cout << "OVERFLOW\n";
            continue;
        }

        std::cout << toBase(value, T) << '\n';
    }

    return 0;
}
