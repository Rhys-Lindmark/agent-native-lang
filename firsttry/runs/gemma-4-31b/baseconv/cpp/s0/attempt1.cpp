#include <iostream>
#include <string>
#include <vector>
#include <algorithm>
#include <sstream>

using namespace std;

typedef __uint128_t uint128;

bool isValidBase(const string& s) {
    if (s.empty()) return false;
    if (s[0] == '0') return false;
    if (s[0] == '-' || s[0] == '+') return false;
    for (char c : s) if (!isdigit(c)) return false;
    try {
        int val = stoi(s);
        return val >= 2 && val <= 36;
    } catch (...) {
        return false;
    }
}

int charToVal(char c) {
    if (c >= '0' && c <= '9') return c - '0';
    if (c >= 'a' && c <= 'z') return c - 'a' + 10;
    if (c >= 'A' && c <= 'Z') return c - 'A' + 10;
    return -1;
}

char valToChar(int v) {
    if (v >= 0 && v <= 9) return (char)('0' + v);
    return (char)('a' + (v - 10));
}

void solve() {
    string line;
    while (getline(cin, line)) {
        if (line.empty()) continue;
        stringstream ss(line);
        string f_str, t_str, d_str;
        
        if (!(ss >> f_str >> t_str >> d_str)) {
            cout << "ERR" << endl;
            continue;
        }
        
        string extra;
        if (ss >> extra) {
            cout << "ERR" << endl;
            continue;
        }

        if (!isValidBase(f_str) || !isValidBase(t_str)) {
            cout << "ERR" << endl;
            continue;
        }

        int F = stoi(f_str);
        int T = stoi(t_str);
        
        uint128 value = 0;
        bool overflow = false;
        bool invalid_digit = false;

        for (char c : d_str) {
            int digit = charToVal(c);
            if (digit == -1 || digit >= F) {
                invalid_digit = true;
                break;
            }
            value = value * F + digit;
            if (value >= ((uint128)1 << 64)) {
                overflow = true;
            }
        }

        if (invalid_digit) {
            cout << "ERR" << endl;
        } else if (overflow) {
            cout << "OVERFLOW" << endl;
        } else {
            if (value == 0) {
                cout << "0" << endl;
            } else {
                string result = "";
                uint128 temp = value;
                while (temp > 0) {
                    result += valToChar((int)(temp % T));
                    temp /= T;
                }
                reverse(result.begin(), result.end());
                cout << result << endl;
            }
        }
    }
}

int main() {
    ios_base::sync_with_stdio(false);
    cin.tie(NULL);
    solve();
    return 0;
}

