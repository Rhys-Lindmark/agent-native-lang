#include <iostream>
#include <string>
#include <vector>
#include <algorithm>
#include <cctype>

using namespace std;

typedef unsigned __int128 uint128;

bool isValidBase(const string& s, int& base) {
    if (s.empty()) return false;
    if (s.size() > 1 && s[0] == '0') return false;
    if (s[0] == '-' || s[0] == '+') return false;
    for (char c : s) if (!isdigit(c)) return false;
    try {
        long long val = stoll(s);
        if (val < 2 || val > 36) return false;
        base = (int)val;
        return true;
    } catch (...) {
        return false;
    }
}

int getDigitValue(char c) {
    if (isdigit(c)) return c - '0';
    if (isalpha(c)) return tolower(c) - 'a' + 10;
    return -1;
}

void process() {
    string line;
    while (getline(cin, line)) {
        if (line.empty()) continue;
        
        vector<string> tokens;
        string current;
        for (char c : line) {
            if (c == ' ') {
                if (!current.empty()) tokens.push_back(current);
                current = "";
            } else {
                current += c;
            }
        }
        if (!current.empty()) tokens.push_back(current);

        if (tokens.size() != 3) {
            cout << "ERR" << endl;
            continue;
        }

        int F, T;
        if (!isValidBase(tokens[0], F) || !isValidBase(tokens[1], T)) {
            cout << "ERR" << endl;
            continue;
        }

        string D = tokens[2];
        uint128 value = 0;
        bool overflow = false;
        bool invalid = false;

        for (char c : D) {
            int digit = getDigitValue(c);
            if (digit == -1 || digit >= F) {
                invalid = true;
                break;
            }
            value = value * F + digit;
            if (value >= (uint128)1 << 64) {
                overflow = true;
            }
        }

        if (invalid) {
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
                    int rem = (int)(temp % T);
                    if (rem < 10) result += (char)('0' + rem);
                    else result += (char)('a' + rem - 10);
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
    process();
    return 0;
}
