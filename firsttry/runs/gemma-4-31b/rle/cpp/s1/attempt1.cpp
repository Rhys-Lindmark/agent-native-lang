#include <iostream>
#include <string>
#include <vector>
#include <cctype>

/**
 * Task: Run-length encode and decode ASCII letters.
 * Compilation: g++ -std=c++20 -O2
 */

void encode(const std::string& s) {
    if (s.empty()) {
        std::cout << "\n";
        return;
    }
    
    std::string result;
    size_t n = s.length();
    for (size_t i = 0; i < n; ) {
        char current = s[i];
        size_t count = 0;
        while (i < n && s[i] == current) {
            count++;
            i++;
        }
        result += std::to_string(count);
        result += current;
    }
    std::cout << result << "\n";
}

void decode(const std::string& s) {
    if (s.empty()) {
        std::cout << "\n";
        return;
    }

    std::string result;
    size_t i = 0;
    while (i < s.length()) {
        // Count must start with a digit
        if (!std::isdigit(s[i])) {
            std::cout << "ERR\n";
            return;
        }

        // Leading zero check: count >= 1 and no leading zeros
        if (s[i] == '0') {
            std::cout << "ERR\n";
            return;
        }

        // Extract number
        std::string num_str;
        while (i < s.length() && std::isdigit(s[i])) {
            num_str += s[i++];
        }

        // After number, there must be a letter
        if (i >= s.length() || !std::isalpha(static_cast<unsigned char>(s[i]))) {
            std::cout << "ERR\n";
            return;
        }

        char letter = s[i++];
        try {
            long long count = std::stoll(num_str);
            // Safety check for reasonable memory/time, though task implies standard RLE
            for (long long j = 0; j < count; ++j) {
                result += letter;
            }
        } catch (...) {
            std::cout << "ERR\n";
            return;
        }
    }
    std::cout << result << "\n";
}

int main() {
    // Optimize I/O
    std::ios_base::sync_with_stdio(false);
    std::cin.tie(NULL);

    std::string line;
    while (std::getline(std::cin, line)) {
        if (line.empty()) continue;

        char cmd = line[0];
        // The input format is "<cmd> <s-string>"
        // s-string starts from index 2. If line length is 1, s is empty.
        std::string s = (line.length() > 2) ? line.substr(2) : "";
        
        // Edge case: line is just "E" or "D" without trailing space
        // The prompt says "one space, then the rest of the line"
        // If line is exactly "E" or "D", we treat s as empty.
        if (line.length() == 1) {
            s = "";
        } else if (line.length() == 2 && line[1] != ' ') {
            // This case handles unexpected formatting, treat as invalid or empty
            // Based on prompt, "E <s>" implies space is the separator.
            s = ""; 
        }

        if (cmd == 'E') {
            encode(s);
        } else if (cmd == 'D') {
            decode(s);
        }
    }

    return 0;
}
