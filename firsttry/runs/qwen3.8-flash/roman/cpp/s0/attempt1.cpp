#include <iostream>
#include <string>
#include <sstream>
#include <vector>

// Convert integer to Roman numeral string (canonical form)
std::string intToRoman(int num) {
    if (num < 1 || num > 3999) return "";
    
    struct Pair { int value; std::string symbol; };
    static const Pair pairs[] = {
        {1000, "M"}, {900, "CM"}, {500, "D"}, {400, "CD"},
        {100, "C"}, {90, "XC"}, {50, "L"}, {40, "XL"},
        {10, "X"}, {9, "IX"}, {5, "V"}, {4, "IV"}, {1, "I"}
    };
    
    std::string result;
    for (const auto& p : pairs) {
        while (num >= p.value) {
            result += p.symbol;
            num -= p.value;
        }
    }
    return result;
}

// Validate and convert Roman numeral string to integer.
// Returns -1 if invalid.
int romanToInt(const std::string& s) {
    if (s.empty()) return -1;
    
    // First, check that all characters are valid uppercase Roman numerals
    for (char c : s) {
        if (c != 'I' && c != 'V' && c != 'X' && c != 'L' && 
            c != 'C' && c != 'D' && c != 'M') {
            return -1;
        }
    }
    
    // Map characters to values
    auto val = [](char c) -> int {
        switch(c) {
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
    
    // Parse the Roman numeral using standard subtractive rules
    int total = 0;
    size_t i = 0;
    while (i < s.size()) {
        int currentVal = val(s[i]);
        
        // Check for subtractive combinations
        if (i + 1 < s.size()) {
            int nextVal = val(s[i+1]);
            if (currentVal < nextVal) {
                // Subtractive pair
                if ((currentVal == 1 && (nextVal == 5 || nextVal == 10)) ||
                    (currentVal == 10 && (nextVal == 50 || nextVal == 100)) ||
                    (currentVal == 100 && (nextVal == 500 || nextVal == 1000))) {
                    total += nextVal - currentVal;
                    i += 2;
                    continue;
                } else {
                    // Invalid subtractive combination like IC, VX, etc.
                    return -1;
                }
            }
        }
        
        // For non-subtractive cases, we need to validate the canonical form
        // We'll collect this digit group and validate it later by round-tripping
        
        // Actually, let's take a different approach: parse greedily but then
        // validate by converting back to Roman and comparing with input.
        total += currentVal;
        i++;
    }
    
    // Now validate: convert total back to Roman and compare with original string
    // This ensures canonical form
    if (total < 1 || total > 3999) return -1;
    
    std::string canonical = intToRoman(total);
    if (canonical != s) return -1;
    
    return total;
}

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    
    std::string line;
    while (std::getline(std::cin, line)) {
        // Skip blank lines (only whitespace or empty)
        bool blank = true;
        for (char c : line) {
            if (!std::isspace(static_cast<unsigned char>(c))) {
                blank = false;
                break;
            }
        }
        if (blank) continue;
        
        std::istringstream iss(line);
        std::string cmd;
        iss >> cmd;
        
        if (cmd == "toroman") {
            std::string nstr;
            if (!(iss >> nstr)) {
                std::cout << "ERR\n";
                continue;
            }
            // Check no extra tokens
            std::string extra;
            if (iss >> extra) {
                std::cout << "ERR\n";
                continue;
            }
            
            // Validate nstr: must be digits only, no leading zero (except "0" itself is not in range), no sign
            if (nstr.empty()) {
                std::cout << "ERR\n";
                continue;
            }
            for (char c : nstr) {
                if (!std::isdigit(static_cast<unsigned char>(c))) {
                    std::cout << "ERR\n";
                    goto next_line;
                }
            }
            // No leading zeros unless the number is just "0", but 0 is out of range anyway
            if (nstr[0] == '0' && nstr.size() > 1) {
                std::cout << "ERR\n";
                goto next_line;
            }
            
            try {
                long val = std::stol(nstr);
                if (val < 1 || val > 3999) {
                    std::cout << "ERR\n";
                    goto next_line;
                }
                std::string roman = intToRoman(static_cast<int>(val));
                std::cout << roman << "\n";
            } catch (...) {
                std::cout << "ERR\n";
            }
            next_line:;
        } else if (cmd == "fromroman") {
            std::string s;
            if (!(iss >> s)) {
                std::cout << "ERR\n";
                continue;
            }
            std::string extra;
            if (iss >> extra) {
                std::cout << "ERR\n";
                continue;
            }
            
            int val = romanToInt(s);
            if (val < 0) {
                std::cout << "ERR\n";
            } else {
                std::cout << val << "\n";
            }
        } else if (cmd == "add") {
            std::string s1, s2;
            if (!(iss >> s1 >> s2)) {
                std::cout << "ERR\n";
                continue;
            }
            std::string extra;
            if (iss >> extra) {
                std::cout << "ERR\n";
                continue;
            }
            
            int v1 = romanToInt(s1);
            int v2 = romanToInt(s2);
            if (v1 < 0 || v2 < 0) {
                std::cout << "ERR\n";
                continue;
            }
            int sum = v1 + v2;
            if (sum < 1 || sum > 3999) {
                std::cout << "ERR\n";
                continue;
            }
            std::string roman = intToRoman(sum);
            std::cout << roman << "\n";
        } else {
            std::cout << "ERR\n";
        }
    }
    
    return 0;
}
