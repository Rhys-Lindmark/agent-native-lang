#include <iostream>
#include <string>
#include <cctype>
#include <cstdint>
#include <algorithm>
#include <system_error>

using namespace std;

bool is_valid_base(int base) {
    return base >= 2 && base <= 36;
}

int char_to_digit(char c) {
    if (isdigit(c)) return c - '0';
    if (isupper(c)) return 10 + (c - 'A');
    if (islower(c)) return 10 + (c - 'a');
    return -1;
}

bool is_valid_digit_in_base(char c, int base) {
    int d = char_to_digit(c);
    return d >= 0 && d < base;
}

bool parse_number(const string& s, int base, uint64_t& value) {
    value = 0;
    for (char c : s) {
        int d = char_to_digit(c);
        if (d < 0 || d >= base) return false;
        if (value > (UINT64_MAX - d) / base) return false;
        value = value * base + d;
    }
    return true;
}

string format_number(uint64_t value, int base) {
    if (value == 0) return "0";
    string result;
    while (value > 0) {
        int r = value % base;
        char c;
        if (r < 10) c = '0' + r;
        else c = 'a' + (r - 10);
        result.push_back(c);
        value /= base;
    }
    reverse(result.begin(), result.end());
    return result;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    string line;
    while (getline(cin, line)) {
        if (line.empty()) continue;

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

        int F, T;
        auto parse_base = [](const string& s) -> pair<bool, int> {
            if (s.empty() || s[0] == '+' || s[0] == '-') return {false, 0};
            size_t idx = 0;
            int base;
            try {
                base = stoi(s, &idx);
            } catch (...) {
                return {false, 0};
            }
            if (idx != s.size()) return {false, 0};
            return {true, base};
        };

        auto f_res = parse_base(f_str);
        if (!f_res.first) {
            cout << "ERR\n";
            continue;
        }
        F = f_res.second;
        if (!is_valid_base(F)) {
            cout << "ERR\n";
            continue;
        }

        auto t_res = parse_base(t_str);
        if (!t_res.first) {
            cout << "ERR\n";
            continue;
        }
        T = t_res.second;
        if (!is_valid_base(T)) {
            cout << "ERR\n";
            continue;
        }

        // Validate D string
        if (d_str.empty()) {
            cout << "ERR\n";
            continue;
        }
        for (char c : d_str) {
            if (!is_valid_digit_in_base(c, F)) {
                cout << "ERR\n";
                goto next_line;
            }
        }

        // Parse D
        uint64_t value;
        if (!parse_number(d_str, F, value)) {
            cout << "OVERFLOW\n";
            goto next_line;
        }

        // Format result
        string result = format_number(value, T);
        cout << result << "\n";

    next_line:
        continue;
    }

    return 0;
}
