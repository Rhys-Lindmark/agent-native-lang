#include <iostream>
#include <string>
#include <vector>
#include <sstream>
#include <map>

using namespace std;

// Mapping for toRoman conversion
struct RomanMapping {
    int value;
    string symbol;
};

const RomanMapping ROMAN_TABLE[] = {
    {1000, "M"}, {900, "CM"}, {500, "D"}, {400, "CD"},
    {100, "C"}, {90, "XC"}, {50, "L"}, {40, "XL"},
    {10, "X"}, {9, "IX"}, {5, "V"}, {4, "IV"}, {1, "I"}
};

string toRoman(int n) {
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

int fromRoman(const string& s) {
    if (s.empty()) return -1;
    
    static map<char, int> vals = {
        {'I', 1}, {'V', 5}, {'X', 10}, {'L', 50}, 
        {'C', 100}, {'D', 500}, {'M', 1000}
    };

    int total = 0;
    int prev_val = 0;
    
    // We process from right to left to easily handle subtractive forms
    for (int i = s.length() - 1; i >= 0; --i) {
        if (vals.find(s[i]) == vals.end()) return -1; // Invalid character
        int current_val = vals[s[i]];
        if (current_val >= prev_val) {
            total += current_val;
        } else {
            total -= current_val;
        }
        prev_val = current_val;
    }

    // To ensure the input was the "canonical" form, we convert it back
    // and check if the resulting string matches the input exactly.
    if (total < 1 || total > 3999) return -1;
    if (toRoman(total) != s) return -1;

    return total;
}

int main() {
    ios_base::sync_with_stdio(false);
    cin.tie(NULL);

    string line;
    while (getline(cin, line)) {
        if (line.empty()) continue;
        
        stringstream ss(line);
        string cmd;
        if (!(ss >> cmd)) continue;

        if (cmd == "toroman") {
            string val_str;
            if (!(ss >> val_str)) {
                cout << "ERR" << "\n";
                continue;
            }
            // Validate integer format: no sign, no leading zero unless it's just '0'
            if (val_str.empty() || (val_str.size() > 1 && val_str[0] == '0') || 
                (val_str[0] == '0' && val_str.size() == 1)) {
                cout << "ERR" << "\n";
                continue;
            }
            for (char c : val_str) if (!isdigit(c)) { 
                cout << "ERR" << "\n"; 
                goto next_line; 
            }
            
            try {
                int n = stoi(val_str);
                string res = toRoman(n);
                cout << res << "\n";
            } catch (...) {
                cout << "ERR" << "\n";
            }
        } else if (cmd == "fromroman") {
            string s;
            if (!(ss >> s)) {
                cout << "ERR" << "\n";
                continue;
            }
            int res = fromRoman(s);
            if (res == -1) cout << "ERR" << "\n";
            else cout << res << "\n";
        } else if (cmd == "add") {
            string s1, s2;
            if (!(ss >> s1 >> s2)) {
                cout << "ERR" << "\n";
                continue;
            }
            int v1 = fromRoman(s1);
            int v2 = fromRoman(s2);
            if (v1 == -1 || v2 == -1) {
                cout << "ERR" << "\n";
            } else {
                string res = toRoman(v1 + v2);
                cout << res << "\n";
            }
        } else {
            cout << "ERR" << "\n";
        }
        next_line:;
    }

    return 0;
}
