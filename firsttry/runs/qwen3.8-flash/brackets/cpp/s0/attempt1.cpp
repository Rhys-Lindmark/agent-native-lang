#include <iostream>
#include <string>
#include <vector>
#include <cctype>

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);

    std::string line;
    while (std::getline(std::cin, line)) {
        // Skip completely empty lines
        if (line.empty()) {
            continue;
        }

        // Stack to store pairs: (opening_char, column_1_based)
        std::vector<std::pair<char, int>> stack;
        
        bool error_found = false;
        int error_col = 0;
        int max_depth = 0;

        for (size_t i = 0; i < line.size(); ++i) {
            char c = line[i];
            int col = static_cast<int>(i + 1); // 1-based column

            if (c == '(' || c == '[' || c == '{' || c == '<') {
                stack.push_back({c, col});
                if (static_cast<int>(stack.size()) > max_depth) {
                    max_depth = static_cast<int>(stack.size());
                }
            } else if (c == ')' || c == ']' || c == '}' || c == '>') {
                // Determine the expected opening bracket
                char expected_open;
                switch (c) {
                    case ')': expected_open = '('; break;
                    case ']': expected_open = '['; break;
                    case '}': expected_open = '{'; break;
                    case '>': expected_open = '<'; break;
                    default: expected_open = '\0'; // Should not happen
                }

                if (stack.empty()) {
                    // No opener available
                    error_found = true;
                    error_col = col;
                    break;
                }

                char top_open = stack.back().first;
                if (top_open != expected_open) {
                    // Mismatched bracket
                    error_found = true;
                    error_col = col;
                    break;
                } else {
                    // Matched, pop
                    stack.pop_back();
                }
            }
            // Other characters are ignored
        }

        if (error_found) {
            std::cout << "ERR " << error_col << "\n";
        } else if (!stack.empty()) {
            // Unclosed brackets remain. The problem states:
            // "if the scan ends with openers still unclosed, c is the column 
            // of the most recently opened one that is still unclosed."
            // The most recently opened unclosed one is at the top of the stack.
            error_col = stack.back().second;
            std::cout << "ERR " << error_col << "\n";
        } else {
            std::cout << "OK " << max_depth << "\n";
        }
    }

    return 0;
}
