#include <iostream>
#include <string>
#include <vector>
#include <unordered_map>
#include <cctype>
#include <algorithm>

using namespace std;

const vector<pair<int, string>> int_to_roman = {
    {1000, "M"}, {900, "CM"}, {500, "D"}, {400, "CD"},
    {100, "C"}, {90, "XC"}, {50, "L"}, {40, "XL"},
    {10, "X"}, {9, "IX"}, {5, "V"}, {4, "IV"}, {1, "I"}
};

const unordered_map<char, int> roman_to_int = {
    {'I', 1}, {'V', 5}, {'X', 10}, {'L', 50},
    {'C', 100}, {'D', 500}, {'M', 1000}
};

string int_to_roman_num(int num) {
    if (num < 1 || num > 3999) return "ERR";
    string result;
    for (const auto& [value, symbol] : int_to_roman) {
        while (num >= value) {
            result += symbol;
            num -= value;
        }
    }
    return result;
}

int roman_to_int_num(const string& s) {
    if (s.empty()) return -1;
    int total = 0;
    int prev_value = 0;
    for (size_t i = 0; i < s.size(); ++i) {
        char c = s[i];
        auto it = roman_to_int.find(c);
        if (it == roman_to_int.end()) return -1;
        int value = it->second;
        if (value > prev_value) {
            // Check for valid subtractive combinations
            if ((prev_value == 1 && (value == 5 || value == 10)) ||
                (prev_value == 10 && (value == 50 || value == 100)) ||
                (prev_value == 100 && (value == 500 || value == 1000))) {
                total += value - prev_value;
                prev_value = 0;
                continue;
            } else {
                return -1;
            }
        }
        total += value;
        prev_value = value;
    }
    return total;
}

bool is_valid_roman(const string& s) {
    if (s.empty()) return false;
    int total = 0;
    int prev_value = 0;
    int repeat_count = 1;
    for (size_t i = 0; i < s.size(); ++i) {
        char c = s[i];
        auto it = roman_to_int.find(c);
        if (it == roman_to_int.end()) return false;
        int value = it->second;

        // Check for invalid subtractive combinations
        if (i > 0 && value > prev_value) {
            if ((prev_value == 1 && (value == 5 || value == 10)) ||
                (prev_value == 10 && (value == 50 || value == 100)) ||
                (prev_value == 100 && (value == 500 || value == 1000))) {
                // Valid subtractive combination, reset repeat count
                repeat_count = 1;
            } else {
                return false;
            }
        } else {
            // Check for too many repeats
            if (value == prev_value) {
                repeat_count++;
                if ((value == 5 || value == 50 || value == 500) && repeat_count > 1) return false;
                if (repeat_count > 3) return false;
            } else {
                repeat_count = 1;
            }
        }
        prev_value = value;
    }
    // Final check for valid numeral
    int num = roman_to_int_num(s);
    return num >= 1 && num <= 3999;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    string line;
    while (getline(cin, line)) {
        if (line.empty()) continue;

        vector<string> tokens;
        size_t start = 0;
        size_t end = line.find(' ');
        while (end != string::npos) {
            tokens.push_back(line.substr(start, end - start));
            start = end + 1;
            end = line.find(' ', start);
        }
        tokens.push_back(line.substr(start));

        if (tokens[0] == "toroman") {
            if (tokens.size() != 2) {
                cout << "ERR\n";
                continue;
            }
            try {
                int num = stoi(tokens[1]);
                string roman = int_to_roman_num(num);
                cout << roman << '\n';
            } catch (...) {
                cout << "ERR\n";
            }
        } else if (tokens[0] == "fromroman") {
            if (tokens.size() != 2) {
                cout << "ERR\n";
                continue;
            }
            string roman = tokens[1];
            if (!is_valid_roman(roman)) {
                cout << "ERR\n";
                continue;
            }
            int num = roman_to_int_num(roman);
            cout << num << '\n';
        } else if (tokens[0] == "add") {
            if (tokens.size() != 3) {
                cout << "ERR\n";
                continue;
            }
            string s1 = tokens[1];
            string s2 = tokens[2];
            if (!is_valid_roman(s1) || !is_valid_roman(s2)) {
                cout << "ERR\n";
                continue;
            }
            int num1 = roman_to_int_num(s1);
            int num2 = roman_to_int_num(s2);
            if (num1 < 1 || num1 > 3999 || num2 < 1 || num2 > 3999) {
                cout << "ERR\n";
                continue;
            }
            int sum = num1 + num2;
            if (sum < 1 || sum > 3999) {
                cout << "ERR\n";
                continue;
            }
            cout << int_to_roman_num(sum) << '\n';
        } else {
            cout << "ERR\n";
        }
    }

    return 0;
}
