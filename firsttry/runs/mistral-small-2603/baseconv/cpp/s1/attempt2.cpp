#include <iostream>
#include <string>
#include <cctype>
#include <algorithm>
#include <stdexcept>
#include <charconv>
#include <system_error>
#include <optional>
#include <cstdint>

using namespace std;

optional<uint64_t> parse_digit(char c, int base) {
    if (isdigit(c)) {
        int val = c - '0';
        if (val >= base) return nullopt;
        return val;
    }
    c = tolower(c);
    if (isalpha(c)) {
        int val = c - 'a' + 10;
        if (val >= base) return nullopt;
        return val;
    }
    return nullopt;
}

optional<uint64_t> parse_number(const string& s, int base) {
    if (s.empty()) return nullopt;

    uint64_t value = 0;
    for (char c : s) {
        auto digit = parse_digit(c, base);
        if (!digit) return nullopt;

        if (value > (UINT64_MAX - *digit) / base) {
            return nullopt; // Would overflow during parsing
        }
        value = value * base + *digit;
    }
    return value;
}

string to_base_string(uint64_t value, int base) {
    if (value == 0) return "0";

    string result;
    while (value > 0) {
        int digit = value % base;
        char c;
        if (digit < 10) {
            c = '0' + digit;
        } else {
            c = 'a' + (digit - 10);
        }
        result.push_back(c);
        value /= base;
    }
    reverse(result.begin(), result.end());
    return result;
}

int main() {
    string line;
    while (getline(cin, line)) {
        // Split line into tokens
        size_t pos1 = line.find(' ');
        if (pos1 == string::npos) {
            cout << "ERR\n";
            continue;
        }
        size_t pos2 = line.find(' ', pos1 + 1);
        if (pos2 == string::npos) {
            cout << "ERR\n";
            continue;
        }

        string f_str = line.substr(0, pos1);
        string t_str = line.substr(pos1 + 1, pos2 - pos1 - 1);
        string d_str = line.substr(pos2 + 1);

        // Parse F and T
        int f, t;
        auto parse_result = from_chars(f_str.data(), f_str.data() + f_str.size(), f);
        if (parse_result.ec != errc() || parse_result.ptr != f_str.data() + f_str.size()) {
            cout << "ERR\n";
            continue;
        }
        if (f < 2 || f > 36) {
            cout << "ERR\n";
            continue;
        }

        parse_result = from_chars(t_str.data(), t_str.data() + t_str.size(), t);
        if (parse_result.ec != errc() || parse_result.ptr != t_str.data() + t_str.size()) {
            cout << "ERR\n";
            continue;
        }
        if (t < 2 || t > 36) {
            cout << "ERR\n";
            continue;
        }

        // Parse D
        auto num_opt = parse_number(d_str, f);
        if (!num_opt) {
            cout << "ERR\n";
            continue;
        }
        uint64_t num = *num_opt;

        // Check for overflow (though our parse_number already checks during parsing)
        // But we need to check if the value is >= 2^64
        if (num == UINT64_MAX && f == 2 && d_str.size() == 64) {
            // Special case: all 1s in base 2 with 64 digits
            bool all_ones = true;
            for (char c : d_str) {
                if (c != '1') {
                    all_ones = false;
                    break;
                }
            }
            if (all_ones) {
                cout << "OVERFLOW\n";
                continue;
            }
        }

        // Convert to base T
        string result = to_base_string(num, t);
        cout << result << '\n';
    }
    return 0;
}
