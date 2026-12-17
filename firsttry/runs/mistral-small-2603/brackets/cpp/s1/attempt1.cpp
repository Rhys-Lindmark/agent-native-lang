#include <iostream>
#include <stack>
#include <string>
#include <cctype>

int main() {
    std::string line;
    while (std::getline(std::cin, line)) {
        if (line.empty()) continue;

        std::stack<std::pair<char, int>> openers;
        bool error = false;
        int error_col = 0;
        int max_depth = 0;

        for (int col = 0; col < line.size(); ++col) {
            char c = line[col];
            if (c == '(' || c == '[' || c == '{' || c == '<') {
                openers.emplace(c, col + 1);
                max_depth = std::max(max_depth, static_cast<int>(openers.size()));
            } else if (c == ')' || c == ']' || c == '}' || c == '>') {
                if (openers.empty()) {
                    error = true;
                    error_col = col + 1;
                    break;
                }
                auto [opener, opener_col] = openers.top();
                openers.pop();
                char expected;
                switch (opener) {
                    case '(': expected = ')'; break;
                    case '[': expected = ']'; break;
                    case '{': expected = '}'; break;
                    case '<': expected = '>'; break;
                    default: expected = '\0'; // unreachable
                }
                if (expected != c) {
                    error = true;
                    error_col = col + 1;
                    break;
                }
            }
        }

        if (error) {
            std::cout << "ERR " << error_col << '\n';
        } else if (!openers.empty()) {
            error_col = openers.top().second;
            std::cout << "ERR " << error_col << '\n';
        } else {
            std::cout << "OK " << max_depth << '\n';
        }
    }
    return 0;
}
