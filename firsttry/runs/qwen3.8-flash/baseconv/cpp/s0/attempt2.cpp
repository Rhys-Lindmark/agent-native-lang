#include <iostream>
#include <string>
#include <vector>
#include <cctype>
#include <cstdint>
#include <limits>
#include <algorithm>

using namespace std;

// Helper to convert a character digit to its value (0-35)
int charToValue(char c) {
    if (c >= '0' && c <= '9') return c - '0';
    if (c >= 'a' && c <= 'z') return 10 + (c - 'a');
    if (c >= 'A' && c <= 'Z') return 10 + (c - 'A');
    return -1; // Invalid character for any base
}

// Helper to check if a string represents a valid decimal integer from 2 to 36 without leading zeros or sign
bool isValidBaseString(const string& s, int& baseOut) {
    if (s.empty()) return false;
    
    // Check for non-digit characters and leading zeros
    // The spec says: "decimal integer from 2 to 36 written without sign or leading zeros"
    // So "0", "01", "+10", "-10", "abc" are invalid.
    
    // Must be all digits
    for (char c : s) {
        if (!isdigit(static_cast<unsigned char>(c))) {
            return false;
        }
    }
    
    // No leading zeros unless the number is just "0"? 
    // But bases are 2-36, so "0" is not a valid base anyway.
    // If length > 1 and first char is '0', it's a leading zero -> invalid.
    if (s.length() > 1 && s[0] == '0') {
        return false;
    }
    
    // Parse to integer safely
    long val = 0;
    for (char c : s) {
        val = val * 10 + (c - '0');
        if (val > 36) return false; // Early exit if too big
    }
    
    if (val < 2 || val > 36) {
        return false;
    }
    
    baseOut = static_cast<int>(val);
    return true;
}

// Convert string D in base F to uint64_t value.
// Returns:
//   0: Success, value stored in outVal
//   1: ERR (invalid digit in D)
//   2: OVERFLOW (value >= 2^64)
int convertToUint64(const string& d, int baseF, uint64_t& outVal) {
    if (d.empty()) {
        return 1; // ERR, though input parsing ensures at least one token? Spec says "one or more digits". Empty D shouldn't happen if tokens are non-empty, but safe check.
    }
    
    uint64_t result = 0;
    const uint64_t MAX_UINT64 = numeric_limits<uint64_t>::max();
    
    for (char c : d) {
        int digitVal = charToValue(c);
        
        // Check if digit is valid for base F
        if (digitVal < 0 || digitVal >= baseF) {
            return 1; // ERR
        }
        
        // Check for overflow before multiplication/addition
        // We want to compute result = result * baseF + digitVal
        // Overflow occurs if result > (MAX_UINT64 - digitVal) / baseF
        
        // First check if result * baseF would overflow
        if (result > MAX_UINT64 / static_cast<uint64_t>(baseF)) {
            return 2; // OVERFLOW
        }
        
        uint64_t multiplied = result * static_cast<uint64_t>(baseF);
        
        // Now check if adding digitVal causes overflow
        if (multiplied > MAX_UINT64 - static_cast<uint64_t>(digitVal)) {
            return 2; // OVERFLOW
        }
        
        result = multiplied + static_cast<uint64_t>(digitVal);
    }
    
    outVal = result;
    return 0; // Success
}

// Convert uint64_t value to string in base T using lowercase letters
string convertFromUint64(uint64_t value, int baseT) {
    if (value == 0) {
        return "0";
    }
    
    string digits = "0123456789abcdefghijklmnopqrstuvwxyz";
    string result;
    
    while (value > 0) {
        int remainder = static_cast<int>(value % baseT);
        result.push_back(digits[remainder]);
        value /= baseT;
    }
    
    reverse(result.begin(), result.end());
    return result;
}

void processLine(const string& line) {
    // Split by single spaces as per spec "tokens separated by single spaces"
    // However, standard splitting logic is safer. The spec implies strict format.
    // Let's parse manually to ensure exactly 3 tokens separated by single spaces.
    
    vector<string> tokens;
    size_t start = 0;
    size_t pos = 0;
    int tokenCount = 0;
    
    // Simple split by space
    while (pos < line.length()) {
        if (line[pos] == ' ') {
            tokens.push_back(line.substr(start, pos - start));
            start = pos + 1;
            tokenCount++;
            
            // Check for double spaces or trailing space issues implicitly by checking next char
            // If we have two consecutive spaces, the next token will be empty.
            if (start < line.length() && line[start] == ' ') {
                 // Consecutive spaces means an empty token which is invalid structure
                 // But let's just collect tokens and validate count later.
            }
        }
        pos++;
    }
    // Add last token
    if (start <= line.length()) {
        tokens.push_back(line.substr(start));
        tokenCount++;
    }
    
    // The problem states: "Each non-empty input line is F T D (tokens separated by single spaces)"
    // "A line that does not have exactly three tokens prints ERR."
    
    if (tokens.size() != 3) {
        cout << "ERR" << endl;
        return;
    }
    
    string strF = tokens[0];
    string strT = tokens[1];
    string strD = tokens[2];
    
    int baseF, baseT;
    
    // Validate F
    if (!isValidBaseString(strF, baseF)) {
        cout << "ERR" << endl;
        return;
    }
    
    // Validate T
    if (!isValidBaseString(strT, baseT)) {
        cout << "ERR" << endl;
        return;
    }
    
    // Process D
    uint64_t value;
    int status = convertToUint64(strD, baseF, value);
    
    if (status == 1) {
        cout << "ERR" << endl;
        return;
    } else if (status == 2) {
        cout << "OVERFLOW" << endl;
        return;
    }
    
    // Success
    string output = convertFromUint64(value, baseT);
    cout << output << endl;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    
    string line;
    while (getline(cin, line)) {
        // Skip empty lines? The problem says "Each non-empty input line".
        // If getline returns an empty string, it might be an empty line.
        // Usually, we should ignore completely empty lines if they don't contain data.
        // However, "non-empty input line" suggests we only process lines with content.
        // If the input has blank lines, should we print ERR?
        // "Each non-empty input line is ..." implies empty lines are ignored or not part of the test set.
        // Let's assume empty lines are skipped.
        if (line.empty()) {
            continue;
        }
        processLine(line);
    }
    
    return 0;
}
