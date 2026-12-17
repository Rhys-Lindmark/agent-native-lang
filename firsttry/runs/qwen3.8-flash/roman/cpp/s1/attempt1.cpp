#include <iostream>
#include <string>
#include <vector>
#include <map>
#include <sstream>
#include <cctype>

// Convert integer to Roman numeral (1-3999)
std::string intToRoman(int num) {
    if (num < 1 || num > 3999) return "";
    
    struct Pair {
        int value;
        std::string numeral;
    };
    
    static const Pair pairs[] = {
        {1000, "M"},
        {900, "CM"},
        {500, "D"},
        {400, "CD"},
        {100, "C"},
        {90, "XC"},
        {50, "L"},
        {40, "XL"},
        {10, "X"},
        {9, "IX"},
        {5, "V"},
        {4, "IV"},
        {1, "I"}
    };
    
    std::string result;
    for (const auto& p : pairs) {
        while (num >= p.value) {
            result += p.numeral;
            num -= p.value;
        }
    }
    return result;
}

// Check if a string is a valid canonical Roman numeral and convert to integer
// Returns -1 if invalid
int romanToInt(const std::string& s) {
    if (s.empty()) return -1;
    
    // All characters must be uppercase Roman numeral symbols
    for (char c : s) {
        if (c != 'I' && c != 'V' && c != 'X' && c != 'L' && 
            c != 'C' && c != 'D' && c != 'M') {
            return -1;
        }
    }
    
    // Map of Roman numeral values
    auto getValue = [](char c) -> int {
        switch (c) {
            case 'I': return 1;
            case 'V': return 5;
            case 'X': return 10;
            case 'L': return 50;
            case 'C': return 100;
            case 'D': return 500;
            case 'M': return 1000;
            default: return 0;
        }
    };
    
    int total = 0;
    int n = s.size();
    
    for (int i = 0; i < n; ++i) {
        int val = getValue(s[i]);
        if (val == 0) return -1;
        
        // Check for subtractive notation validity
        if (i + 1 < n) {
            int nextVal = getValue(s[i + 1]);
            if (nextVal > val) {
                // Subtractive pair found
                // Valid subtractive pairs: IV(4), IX(9), XL(40), XC(90), CD(400), CM(900)
                bool validSubtract = false;
                if (s[i] == 'I' && (s[i+1] == 'V' || s[i+1] == 'X')) validSubtract = true;
                else if (s[i] == 'X' && (s[i+1] == 'L' || s[i+1] == 'C')) validSubtract = true;
                else if (s[i] == 'C' && (s[i+1] == 'D' || s[i+1] == 'M')) validSubtract = true;
                
                if (!validSubtract) return -1;
                
                total += nextVal - val;
                i++; // Skip the next character since we processed it
            } else {
                total += val;
            }
        } else {
            total += val;
        }
    }
    
    // Verify that the computed number converts back to the same string (canonical form check)
    std::string reconverted = intToRoman(total);
    if (reconverted != s) return -1;
    
    return total;
}

bool isValidIntegerString(const std::string& s) {
    if (s.empty()) return false;
    for (size_t i = 0; i < s.size(); ++i) {
        if (!std::isdigit(static_cast<unsigned char>(s[i]))) return false;
    }
    // No leading zeros unless the number itself is zero (but range is 1-3999, so no zero allowed as input for toroman)
    if (s[0] == '0') return false;
    return true;
}

int main() {
    std::ios_base::sync_with_stdio(false);
    std::cin.tie(nullptr);
    
    std::string line;
    while (std::getline(std::cin, line)) {
        // Skip blank lines (only whitespace or empty)
        bool allBlank = true;
        for (char c : line) {
            if (!std::isspace(static_cast<unsigned char>(c))) {
                allBlank = false;
                break;
            }
        }
        if (allBlank) continue;
        
        // Parse tokens separated by single spaces
        std::vector<std::string> tokens;
        std::stringstream ss(line);
        std::string token;
        while (ss >> token) {
            tokens.push_back(token);
        }
        
        if (tokens.empty()) continue;
        
        const std::string& cmd = tokens[0];
        
        if (cmd == "toroman") {
            if (tokens.size() != 2) {
                std::cout << "ERR\n";
                continue;
            }
            const std::string& numStr = tokens[1];
            if (!isValidIntegerString(numStr)) {
                std::cout << "ERR\n";
                continue;
            }
            long long num = 0;
            try {
                num = std::stoll(numStr);
            } catch (...) {
                std::cout << "ERR\n";
                continue;
            }
            if (num < 1 || num > 3999) {
                std::cout << "ERR\n";
                continue;
            }
            std::string roman = intToRoman(static_cast<int>(num));
            if (roman.empty()) {
                std::cout << "ERR\n";
            } else {
                std::cout << roman << "\n";
            }
        }
        else if (cmd == "fromroman") {
            if (tokens.size() != 2) {
                std::cout << "ERR\n";
                continue;
            }
            const std::string& roman = tokens[1];
            int val = romanToInt(roman);
            if (val < 1 || val > 3999) {
                std::cout << "ERR\n";
            } else {
                std::cout << val << "\n";
            }
        }
        else if (cmd == "add") {
            if (tokens.size() != 3) {
                std::cout << "ERR\n";
                continue;
            }
            const std::string& r1 = tokens[1];
            const std::string& r2 = tokens[2];
            int v1 = romanToInt(r1);
            int v2 = romanToInt(r2);
            if (v1 < 1 || v1 > 3999 || v2 < 1 || v2 > 3999) {
                std::cout << "ERR\n";
                continue;
            }
            int sum = v1 + v2;
            if (sum < 1 || sum > 3999) {
                std::cout << "ERR\n";
                continue;
            }
            std::string result = intToRoman(sum);
            if (result.empty()) {
                std::cout << "ERR\n";
            } else {
                std::cout << result << "\n";
            }
        }
        else {
            std::cout << "ERR\n";
        }
    }
    
    return 0;
}
