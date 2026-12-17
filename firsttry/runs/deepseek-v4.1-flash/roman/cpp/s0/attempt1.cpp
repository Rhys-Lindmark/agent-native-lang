#include <iostream>
#include <string>
#include <vector>
#include <charconv>
#include <optional>

using namespace std;

const pair<int, string> roman_table[] = {
    {1000, "M"}, {900, "CM"}, {500, "D"}, {400, "CD"},
    {100, "C"}, {90, "XC"}, {50, "L"}, {40, "XL"},
    {10, "X"}, {9, "IX"}, {5, "V"}, {4, "IV"}, {1, "I"}
};

string to_roman(int n) {
    string result;
    for (auto &[val, sym] : roman_table) {
        while (n >= val) {
            result += sym;
            n -= val;
        }
    }
    return result;
}

// Returns value if s is a canonical roman numeral for 1..3999, else nullopt
optional<int> from_roman(const string &s) {
    if (s.empty()) return nullopt;
    int total = 0;
    size_t i = 0;
    for (auto &[val, sym] : roman_table) {
        while (s.compare(i, sym.size(), sym) == 0) {
            total += val;
            i += sym.size();
            if (total > 3999) return nullopt;
        }
    }
    if (i != s.size()) return nullopt;
    if (total < 1 || total > 3999) return nullopt;
    // verify canonical
    if (to_roman(total) != s) return nullopt;
    return total;
}

// parse unsigned decimal with no sign and no leading zero
optional<int> parse_uint(const string &s) {
    if (s.empty()) return nullopt;
    if (s[0] == '0' && s.size() > 1) return nullopt;
    for (char c : s) if (c < '0' || c > '9') return nullopt;
    if (s.size() > 9) return nullopt;
    long long v = 0;
    for (char c : s) {
        v = v * 10 + (c - '0');
        if (v > 1000000000LL) return nullopt;
    }
    return (int)v;
}

vector<string> split(const string &line) {
    vector<string> tokens;
    size_t i = 0, n = line.size();
    while (i < n) {
        while (i < n && line[i] == ' ') i++;
        if (i >= n) break;
        size_t j = i;
        while (j < n && line[j] != ' ') j++;
        tokens.push_back(line.substr(i, j - i));
        i = j;
    }
    return tokens;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    string line;
    while (getline(cin, line)) {
        auto tokens = split(line);
        if (tokens.empty()) continue;

        const string &cmd = tokens[0];
        if (cmd == "toroman") {
            if (tokens.size() != 2) { cout << "ERR\n"; continue; }
            auto v = parse_uint(tokens[1]);
            if (!v || *v < 1 || *v > 3999) { cout << "ERR\n"; continue; }
            cout << to_roman(*v) << '\n';
        } else if (cmd == "fromroman") {
            if (tokens.size() != 2) { cout << "ERR\n"; continue; }
            auto v = from_roman(tokens[1]);
            if (!v) { cout << "ERR\n"; continue; }
            cout << *v << '\n';
        } else if (cmd == "add") {
            if (tokens.size() != 3) { cout << "ERR\n"; continue; }
            auto a = from_roman(tokens[1]);
            auto b = from_roman(tokens[2]);
            if (!a || !b) { cout << "ERR\n"; continue; }
            int sum = *a + *b;
            if (sum < 1 || sum > 3999) { cout << "ERR\n"; continue; }
            cout << to_roman(sum) << '\n';
        } else {
            cout << "ERR\n";
        }
    }
    return 0;
}
