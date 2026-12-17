#include <iostream>
#include <string>
#include <vector>
#include <cctype>
#include <cstdint>
#include <sstream>
#include <algorithm>

using namespace std;

// Convert a single character to its digit value (0-35), or -1 if invalid
int charToDigit(char c) {
    if (c >= '0' && c <= '9') return c - '0';
    if (c >= 'a' && c <= 'z') return 10 + (c - 'a');
    if (c >= 'A' && c <= 'Z') return 10 + (c - 'A');
    return -1;
}

// Check if a string is a valid decimal integer from 2 to 36 with no leading zeros and no sign
bool isValidBase(const string& s) {
    if (s.empty()) return false;
    // No sign allowed
    if (s[0] == '+' || s[0] == '-') return false;
    // All characters must be digits
    for (char c : s) {
        if (!isdigit(c)) return false;
    }
    // No leading zeros unless the number itself is "0", but base must be 2-36 so "0" is invalid anyway
    if (s.size() > 1 && s[0] == '0') return false;
    // Parse the value
    int val = stoi(s);
    if (val < 2 || val > 36) return false;
    return true;
}

// Convert D from base F to a uint64_t value, checking for overflow and invalid digits
// Returns: 
//   0 = success, result in outVal
//   1 = ERR (invalid digit in D)
//   2 = OVERFLOW
int convertFromBase(const string& D, int F, uint64_t& outVal) {
    if (D.empty()) return 1; // ERR
    
    outVal = 0;
    const uint64_t maxU64 = UINT64_MAX;
    
    for (char c : D) {
        int d = charToDigit(c);
        if (d < 0 || d >= F) {
            return 1; // ERR: invalid digit for base F
        }
        
        // Check if outVal * F would overflow
        if (outVal > maxU64 / static_cast<uint64_t>(F)) {
            return 2; // OVERFLOW
        }
        outVal *= static_cast<uint64_t>(F);
        
        // Check if outVal + d would overflow
        if (outVal > maxU64 - static_cast<uint64_t>(d)) {
            return 2; // OVERFLOW
        }
        outVal += static_cast<uint64_t>(d);
    }
    
    return 0; // Success
}

// Convert a uint64_t value to a string in base T
string convertToBase(uint64_t val, int T) {
    if (val == 0) return "0";
    
    string result;
    while (val > 0) {
        int remainder = val % T;
        val /= T;
        if (remainder < 10) {
            result.push_back('0' + remainder);
        } else {
            result.push_back('a' + (remainder - 10));
        }
    }
    
    reverse(result.begin(), result.end());
    return result;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    
    string line;
    while (getline(cin, line)) {
        // Skip empty lines? The problem says "Each non-empty input line"
        // So we process all lines. If a line is empty, it doesn't have exactly three tokens.
        
        // Tokenize by spaces. The problem says tokens separated by single spaces.
        // But let's be robust: split by whitespace.
        vector<string> tokens;
        istringstream iss(line);
        string token;
        while (iss >> token) {
            tokens.push_back(token);
        }
        
        // Must have exactly 3 tokens
        if (tokens.size() != 3) {
            cout << "ERR\n";
            continue;
        }
        
        const string& Fs = tokens[0];
        const string& Ts = tokens[1];
        const string& Ds = tokens[2];
        
        // Validate F and T first
        if (!isValidBase(Fs) || !isValidBase(Ts)) {
            cout << "ERR\n";
            continue;
        }
        
        int F = stoi(Fs);
        int T = stoi(Ts);
        
        // Now validate and convert D
        uint64_t value;
        int status = convertFromBase(Ds, F, value);
        
        if (status == 1) {
            cout << "ERR\n";
        } else if (status == 2) {
            cout << "OVERFLOW\n";
        } else {
            cout << convertToBase(value, T) << "\n";
        }
    }
    
    return 0;
}
