#include <iostream>
#include <stack>
#include <string>
#include <unordered_map>

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);

    const std::unordered_map<char, char> closing_to_opening = {
        {')', '('},
        {']', '['},
        {'}', '{'},
        {'>', '<'}
    };

    std::string line;
    while (std::getline(std::cin, line)) {
        if (line.empty()) {
            std::cout << "OK 0\n";
            continue;
        }

        std::stack<std::pair<char, int>> openers; // stores (bracket, column)
        int current_depth = 0;
        int max_depth = 0;
        int error_col = -1;
        bool has_error = false;

        for (int col = 0; col < line.size(); ++col) {
            char c = line[col];
            if (closing_to_opening.contains(c)) {
                // It's a closing bracket
                if (openers.empty()) {
                    error_col = col + 1; // 1-based column
                    has_error = true;
                    break;
                }

                auto [expected_opener, opener_col] = openers.top();
                openers.pop();

                if (expected_opener != closing_to_opening.at(c)) {
                    error_col = col + 1; // 1-based column
                    has_error = true;
                    break;
                }

                current_depth--;
            } else if (c == '(' || c == '[' || c == '{' || c == '<') {
                // It's an opening bracket
                openers.emplace(c, col);
                current_depth++;
                max_depth = std::max(max_depth, current_depth);
            }
        }

        if (has_error) {
            std::cout << "ERR " << error_col << '\n';
        } else if (!openers.empty()) {
            // Find the column of the most recent unclosed opener
            error_col = openers.top().second + 1;
            std::cout << "ERR " << error_col << '\n';
        } else {
            std::cout << "OK " << max_depth << '\n';
        }
    }

    return 0;
}
