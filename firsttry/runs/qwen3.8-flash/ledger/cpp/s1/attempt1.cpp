#include <iostream>
#include <string>
#include <map>
#include <sstream>
#include <cctype>

// Helper to check if a string is a positive integer (no leading +, no decimals, etc.)
bool is_positive_integer(const std::string& s) {
    if (s.empty()) return false;
    // Check all characters are digits
    for (char c : s) {
        if (!std::isdigit(static_cast<unsigned char>(c))) {
            return false;
        }
    }
    // Ensure it's not just "0" or something that parses to <= 0
    // Since all chars are digits, we just need to ensure the value > 0.
    // The smallest positive integer represented as a string of digits without leading zeros issue:
    // If the string is "0", it's zero. If it starts with '0' and has length > 1, e.g., "01", 
    // technically in many contexts this might be invalid or interpreted differently.
    // However, the problem says "AMT is an integer token". Usually, standard integers don't have leading zeros.
    // Let's assume strict parsing: must represent a number > 0.
    // We can use stoll but need to handle potential overflow? The problem doesn't specify range, 
    // but typical bank balances fit in long long.
    
    // Simple check: if first char is '0', then the whole string must be "0" to be zero, otherwise it's like "05" which is weird.
    // But strictly, "05" is not a standard integer representation in many parsers unless octal.
    // Let's stick to: all digits, and the numeric value > 0.
    // To avoid overflow issues during simple checks, let's parse carefully.
    
    // Check for leading zeros: if length > 1 and starts with '0', it's likely invalid format for "integer token" 
    // in competitive programming contexts unless specified. However, the prompt says "AMT is an integer token".
    // Let's assume standard decimal representation without leading zeros except for the number 0 itself.
    // But since we require positive, 0 is invalid anyway.
    // So if s[0] == '0', it's either "0" (invalid because not positive) or "0..." (invalid format).
    if (s[0] == '0') {
        return false;
    }
    
    try {
        long long val = std::stoll(s);
        return val > 0;
    } catch (...) {
        return false;
    }
}

int main() {
    std::ios_base::sync_with_stdio(false);
    std::cin.tie(NULL);

    std::map<std::string, long long> accounts;
    std::string line;

    while (std::getline(std::cin, line)) {
        // Ignore blank lines
        if (line.empty()) continue;
        
        std::istringstream iss(line);
        std::string command;
        if (!(iss >> command)) continue;

        if (command == "OPEN") {
            std::string name;
            if (!(iss >> name)) continue; // Malformed line, ignore or error? Task implies well-formed tokens.
            
            if (accounts.find(name) != accounts.end()) {
                std::cout << "ERR exists" << "\n";
            } else {
                accounts[name] = 0;
                std::cout << "OK" << "\n";
            }
        }
        else if (command == "DEPOSIT") {
            std::string name, amt_str;
            if (!(iss >> name >> amt_str)) continue;
            
            bool amount_valid = is_positive_integer(amt_str);
            
            if (accounts.find(name) == accounts.end()) {
                std::cout << "ERR unknown" << "\n";
            } else if (!amount_valid) {
                std::cout << "ERR amount" << "\n";
            } else {
                long long amt = std::stoll(amt_str);
                accounts[name] += amt;
                std::cout << "OK" << "\n";
            }
        }
        else if (command == "WITHDRAW") {
            std::string name, amt_str;
            if (!(iss >> name >> amt_str)) continue;
            
            bool amount_valid = is_positive_integer(amt_str);
            
            if (accounts.find(name) == accounts.end()) {
                std::cout << "ERR unknown" << "\n";
            } else if (!amount_valid) {
                std::cout << "ERR amount" << "\n";
            } else {
                long long amt = std::stoll(amt_str);
                if (accounts[name] < amt) {
                    std::cout << "ERR insufficient" << "\n";
                } else {
                    accounts[name] -= amt;
                    std::cout << "OK" << "\n";
                }
            }
        }
        else if (command == "TRANSFER") {
            std::string from, to, amt_str;
            if (!(iss >> from >> to >> amt_str)) continue;
            
            bool amount_valid = is_positive_integer(amt_str);
            
            bool from_exists = (accounts.find(from) != accounts.end());
            bool to_exists = (accounts.find(to) != accounts.end());
            
            if (!from_exists || !to_exists) {
                std::cout << "ERR unknown" << "\n";
            } else if (from == to) {
                std::cout << "ERR self" << "\n";
            } else if (!amount_valid) {
                std::cout << "ERR amount" << "\n";
            } else {
                long long amt = std::stoll(amt_str);
                if (accounts[from] < amt) {
                    std::cout << "ERR insufficient" << "\n";
                } else {
                    accounts[from] -= amt;
                    accounts[to] += amt;
                    std::cout << "OK" << "\n";
                }
            }
        }
        else if (command == "BALANCE") {
            std::string name;
            if (!(iss >> name)) continue;
            
            if (accounts.find(name) == accounts.end()) {
                std::cout << "ERR unknown" << "\n";
            } else {
                std::cout << accounts[name] << "\n";
            }
        }
        // Unknown commands are ignored based on "Read commands... one per line", implying valid structure.
    }

    long long total = 0;
    for (const auto& pair : accounts) {
        total += pair.second;
    }
    std::cout << "TOTAL " << total << "\n";

    return 0;
}
