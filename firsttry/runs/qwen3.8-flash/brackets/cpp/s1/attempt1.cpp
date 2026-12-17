#include <iostream>
#include <string>
#include <vector>
#include <algorithm>

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    
    std::string line;
    while (std::getline(std::cin, line)) {
        // Skip completely empty lines
        if (line.empty()) {
            continue;
        }
        
        // Stack to track openers: each element is a pair of (character, column)
        // Column is 1-based
        std::vector<std::pair<char, int>> stack;
        int max_depth = 0;
        bool error = false;
        int err_col = -1;
        
        for (size_t i = 0; i < line.size(); ++i) {
            char c = line[i];
            int col = static_cast<int>(i + 1); // 1-based column
            
            if (c == '(' || c == '[' || c == '{' || c == '<') {
                stack.push_back({c, col});
                if (static_cast<int>(stack.size()) > max_depth) {
                    max_depth = static_cast<int>(stack.size());
                }
            } else if (c == ')' || c == ']' || c == '}' || c == '>') {
                char expected_open;
                switch (c) {
                    case ')': expected_open = '('; break;
                    case ']': expected_open = '['; break;
                    case '}': expected_open = '{'; break;
                    case '>': expected_open = '<'; break;
                    default: expected_open = '\0'; // shouldn't happen
                }
                
                if (stack.empty() || stack.back().first != expected_open) {
                    error = true;
                    err_col = col;
                    break;
                } else {
                    stack.pop_back();
                }
            }
            // Other characters are ignored
        }
        
        if (!error && !stack.empty()) {
            // Error due to unclosed brackets
            // The column of the most recently opened one that is still unclosed
            // That's the top of the stack (last pushed opener that wasn't closed)
            error = true;
            err_col = stack.back().second;
        }
        
        if (error) {
            std::cout << "ERR " << err_col << "\n";
        } else {
            std::cout << "OK " << max_depth << "\n";
        }
    }
    
    return 0;
}
