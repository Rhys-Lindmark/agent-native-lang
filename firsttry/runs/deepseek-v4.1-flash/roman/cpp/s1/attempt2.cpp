#include <iostream>
#include <string>
#include <string_view>
#include <vector>
#include <array>
#include <cstdint>

namespace {

constexpr std::array<std::pair<int, std::string_view>, 13> kRomanTable{{
    {1000, "M"}, {900, "CM"}, {500, "D"}, {400, "CD"},
    {100, "C"}, {90, "XC"}, {50, "L"}, {40, "XL"},
    {10, "X"}, {9, "IX"}, {5, "V"}, {4, "IV"}, {1, "I"}
}};

std::string toRoman(int n) {
    std::string out;
    out.reserve(16);
    for (auto [val, sym] : kRomanTable) {
        while (n >= val) {
            out += sym;
            n -= val;
        }
    }
    return out;
}

// Parse a canonical Roman numeral strictly. Returns -1 if invalid.
int fromRoman(std::string_view s) {
    if (s.empty() || s.size() > 15) return -1;
    // Reject any lowercase or non-roman characters early
    for (char c : s) {
        if (c != 'I' && c != 'V' && c != 'X' && c != 'L' &&
            c != 'C' && c != 'D' && c != 'M') {
            return -1;
        }
    }
    int total = 0;
    size_t i = 0;
    for (auto [val, sym] : kRomanTable) {
        while (i + sym.size() <= s.size() && s.substr(i, sym.size()) == sym) {
            total += val;
            i += sym.size();
        }
    }
    if (i != s.size()) return -1;
    if (total < 1 || total > 3999) return -1;
    // Verify canonical: round-trip must match exactly
    if (toRoman(total) != s) return -1;
    return total;
}

// Parse decimal integer with no sign, no leading zero, digits only.
bool parseDecimal(std::string_view s, int& out) {
    if (s.empty()) return false;
    if (s.size() > 1 && s[0] == '0') return false;
    long long v = 0;
    for (char c : s) {
        if (c < '0' || c > '9') return false;
        v = v * 10 + (c - '0');
        if (v > 1000000000LL) return false;
    }
    out = static_cast<int>(v);
    return true;
}

std::vector<std::string_view> tokenize(std::string_view line) {
    std::vector<std::string_view> tokens;
    size_t i = 0;
    while (i < line.size()) {
        while (i < line.size() && line[i] == ' ') ++i;
        if (i >= line.size()) break;
        size_t j = i;
        while (j < line.size() && line[j] != ' ') ++j;
        tokens.push_back(line.substr(i, j - i));
        i = j;
    }
    return tokens;
}

} // namespace

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);

    std::string line;
    while (std::getline(std::cin, line)) {
        if (!line.empty() && line.back() == '\r') line.pop_back();
        auto tokens = tokenize(line);
        if (tokens.empty()) continue;

        std::string_view cmd = tokens[0];

        if (cmd == "toroman") {
            if (tokens.size() != 2) { std::cout << "ERR\n"; continue; }
            int n;
            if (!parseDecimal(tokens[1], n) || n < 1 || n > 3999) {
                std::cout << "ERR\n";
            } else {
                std::cout << toRoman(n) << '\n';
            }
        } else if (cmd == "fromroman") {
            if (tokens.size() != 2) { std::cout << "ERR\n"; continue; }
            int v = fromRoman(tokens[1]);
            if (v < 0) {
                std::cout << "ERR\n";
            } else {
                std::cout << v << '\n';
            }
        } else if (cmd == "add") {
            if (tokens.size() != 3) { std::cout << "ERR\n"; continue; }
            int a = fromRoman(tokens[1]);
            int b = fromRoman(tokens[2]);
            if (a < 0 || b < 0) {
                std::cout << "ERR\n";
            } else {
                int sum = a + b;
                if (sum < 1 || sum > 3999) {
                    std::cout << "ERR\n";
                } else {
                    std::cout << toRoman(sum) << '\n';
                }
            }
        } else {
            std::cout << "ERR\n";
        }
    }
    return 0;
}
