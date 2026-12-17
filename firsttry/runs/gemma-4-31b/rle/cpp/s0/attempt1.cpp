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
        // A valid encoding must start with a digit
        if (!std::isdigit(s[i])) {
            std::cout << "ERR\n";
            return;
        }

        // No leading zeros allowed for the count
        if (s[i] == '0') {
            std::cout << "ERR\n";
            return;
        }

        // Parse the count
        std::string count_str;
        while (i < s.length() && std::isdigit(s[i])) {
            count_str += s[i++];
        }

        // The count must be followed by a letter
        if (i >= s.length() || !std::isalpha(static_cast<unsigned char>(s[i]))) {
            std::cout << "ERR\n";
            return;
        }

        char letter = s[i++];
        try {
            long long count = std::stoll(count_str);
            // count >= 1 is guaranteed by the leading zero check and digit check
            result.append(static_cast<size_t>(count), letter);
        } catch (...) {
            // Handle potential overflow of stoll if the input count is absurdly large
            std::cout << "ERR\n";
            return;
        }
    }
    std::cout << result << "\n";
}

int main() {
    std::ios_base::sync_with_stdio(false);
    std::cin.tie(NULL);

    std::string line;
    while (std::getline(std::cin, line)) {
        if (line.empty()) continue;

        char cmd = line[0];
        // The format is '<cmd> <string>', so the string starts at index 2
        std::string content = "";
        if (line.length() >= 2) {
            // Ensure there is a space at index 1 as per specification
            if (line[1] == ' ') {
                content = line.substr(2);
            } else {
                // This case is technically undefined by "E <s>", 
                // but we treat it as a malformed command or ignore it.
                // Based on the prompt, we assume standard input format.
                continue; 
            }
        } else {
            // Line is just "E" or "D" without space/string
            // The prompt says "E <s>", if <s> is empty, line is "E "
            // If the line is just "E", it doesn't strictly match "E <s>"
            // but we can treat it as empty string.
            if (cmd == 'E' || cmd == 'D') {
                content = "";
            } else {
                continue;
            }
        }

        if (cmd == 'E') {
            encode(content);
        } else if (cmd == 'D') {
            decode(content);
        }
    }

    return 0;
}
