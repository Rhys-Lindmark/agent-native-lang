#include <iostream>
#include <string>
#include <vector>
#include <cctype>
#include <unordered_map>

using namespace std;

const vector<pair<int, string>> roman_value = {
    {1000, "M"}, {900, "CM"}, {500, "D"}, {400, "CD"},
    {100, "C"}, {90, "XC"}, {50, "L"}, {40, "XL"},
    {10, "X"}, {9, "IX"}, {5, "V"}, {4, "IV"}, {1, "I"}
};

string to_roman(int n) {
    string res;
    for (auto [val, sym] : roman_value) {
        while (n >= val) {
            n -= val;
            res += sym;
        }
    }
    return res;
}

int from_roman(const string& s) {
    unordered_map<char, int> roman_map = {
        {'I', 1}, {'V', 5}, {'X', 10}, {'L', 50},
        {'C', 100}, {'D', 500}, {'M', 1000}
    };

    int total = 0;
    int prev_value = 0;

    for (int i = s.size() - 1; i >= 0; i--) {
        char c = s[i];
        if (roman_map.find(c) == roman_map.end()) return -1;

        int value = roman_map[c];
        if (value < prev_value) {
            total -= value;
        } else {
            total += value;
        }
        prev_value = value;
    }

    // Validate the numeral is canonical
    string canonical = to_roman(total);
    if (canonical != s) return -1;
    return total;
}

int main() {
    string line;
    while (getline(cin, line)) {
        if (line.empty()) continue;

        vector<string> tokens;
        string token;
        for (char c : line) {
            if (isspace(c)) {
                if (!token.empty()) {
                    tokens.push_back(token);
                    token.clear();
                }
            } else {
                token += c;
            }
        }
        if (!token.empty()) {
            tokens.push_back(token);
        }

        if (tokens.size() < 2) {
            cout << "ERR\n";
            continue;
        }

        string command = tokens[0];
        if (command == "toroman" && tokens.size() == 2) {
            try {
                int num = stoi(tokens[1]);
                if (num < 1 || num > 3999) {
                    cout << "ERR\n";
                } else {
                    cout << to_roman(num) << '\n';
                }
            } catch (...) {
                cout << "ERR\n";
            }
        } else if (command == "fromroman" && tokens.size() == 2) {
            int val = from_roman(tokens[1]);
            if (val == -1 || val < 1 || val > 3999) {
                cout << "ERR\n";
            } else {
                cout << val << '\n';
            }
        } else if (command == "add" && tokens.size() == 3) {
            int val1 = from_roman(tokens[1]);
            int val2 = from_roman(tokens[2]);
            if (val1 == -1 || val2 == -1 || val1 + val2 < 1 || val1 + val2 > 3999) {
                cout << "ERR\n";
            } else {
                cout << to_roman(val1 + val2) << '\n';
            }
        } else {
            cout << "ERR\n";
        }
    }
    return 0;
}
