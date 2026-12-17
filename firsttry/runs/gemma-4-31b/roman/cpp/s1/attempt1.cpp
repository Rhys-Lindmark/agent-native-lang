#include <iostream>
#include <string>
#include <vector>
#include <map>
#include <algorithm>

using namespace std;

// Mapping for decimal to Roman conversion
struct RomanMapping {
    int value;
    string symbol;
};

const vector<RomanMapping> ROMAN_TABLE = {
    {1000, "M"}, {900, "CM"}, {500, "D"}, {400, "CD"},
    {100, "C"}, {90, "XC"}, {50, "L"}, {40, "XL"},
    {10, "X"}, {9, "IX"}, {5, "V"}, {4, "IV"}, {1, "I"}
};

string to_roman(int n) {
    if (n < 1 || n > 3999) return "ERR";
    string result = "";
    for (const auto& pair : ROMAN_TABLE) {
        while (n >= pair.value) {
            result += pair.symbol;
            n -= pair.value;
        }
    }
    return result;
}

int from_roman(const string& s) {
    if (s.empty()) return -1;
    
    static map<char, int> vals = {{'I', 1}, {'V', 5}, {'X', 10}, {'L', 50}, {'C', 100}, {'D', 500}, {'M', 1000}};
    
    int total = 0;
    int prev_val = 0;
    string reconstructed = "";

    // Process from right to left to handle subtractive notation easily
    for (int i = s.length() - 1; i >= 0; --i) {
        if (vals.find(s[i]) == vals.end()) return -1; // Invalid character
        int curr_val = vals[s[i]];
        if (curr_val >= prev_val) {
            total += curr_val;
        } else {
            total -= curr_val;
        }
        prev_val = curr_val;
    }

    if (total < 1 || total > 3999) return -1;
    
    // Canonical check: the Roman numeral generated from the result must match the input
    if (to_roman(total) != s) return -1;

    return total;
}

int main() {
    ios_base::sync_with_stdio(false);
    cin.tie(NULL);

    string cmd;
    while (cin >> cmd) {
        if (cmd == "toroman") {
            string val_str;
            if (!(cin >> val_str)) break;
            
            // Validate: no sign, no leading zero (unless it's just "0"), digits only
            bool valid_format = true;
            if (val_str.empty()) valid_format = false;
            else {
                if (val_str[0] == '0') valid_format = false;
                for (char c : val_str) if (!isdigit(c)) valid_format = false;
            }

            if (!valid_format) {
                cout << "ERR" << "\n";
            } else {
                try {
                    int n = stoi(val_str);
                    string res = to_roman(n);
                    cout << res << "\n";
                } catch (...) {
                    cout << "ERR" << "\n";
                }
            }
        } else if (cmd == "fromroman") {
            string s;
            if (!(cin >> s)) break;
            int res = from_roman(s);
            if (res == -1) cout << "ERR" << "\n";
            else cout << res << "\n";
        } else if (cmd == "add") {
            string s1, s2;
            if (!(cin >> s1 >> s2)) break;
            int v1 = from_roman(s1);
            int v2 = from_roman(s2);
            if (v1 == -1 || v2 == -1) {
                cout << "ERR" << "\n";
            } else {
                string res = to_roman(v1 + v2);
                cout << res << "\n";
            }
        } else {
            // Unknown command
            string dummy;
            getline(cin, dummy); // consume rest of line
            cout << "ERR" << "\n";
        }
    }

    return 0;
}
