#include <iostream>
#include <string>
#include <vector>
#include <stack>
#include <algorithm>

/**
 * Task: Bracket Balance Checker
 * Brackets: (), [], {}, <>
 * Rules:
 * 1. Correct nesting and matching -> OK <max_depth>
 * 2. Mismatched closing bracket -> ERR <column of closing bracket>
 * 3. Unclosed opening bracket -> ERR <column of last opened bracket>
 */

struct Bracket {
    char type;
    int col;
};

bool is_opener(char c) {
    return c == '(' || c == '[' || c == '{' || c == '<';
}

bool is_closer(char c) {
    return c == ')' || c == ']' || c == '}' || c == '>';
}

char get_partner(char c) {
    if (c == ')') return '(';
    if (c == ']') return '[';
    if (c == '}') return '{';
    if (c == '>') return '<';
    return '\0';
}

int main() {
    // Optimization for fast I/O
    std::ios_base::sync_with_stdio(false);
    std::cin.tie(NULL);

    std::string line;
    while (std::getline(std::cin, line)) {
        if (line.empty()) continue;

        std::vector<Bracket> stack;
        int max_depth = 0;
        bool error = false;
        int error_col = -1;

        for (int i = 0; i < (int)line.length(); ++i) {
            char c = line[i];
            int col = i + 1;

            if (is_opener(c)) {
                stack.push_back({c, col});
                int current_depth = (int)stack.size();
                if (current_depth > max_depth) {
                    max_depth = current_depth;
                }
            } else if (is_closer(c)) {
                if (stack.empty() || stack.back().type != get_partner(c)) {
                    error = true;
                    error_col = col;
                    break;
                } else {
                    stack.pop_back();
                }
            }
        }

        if (!error && !stack.empty()) {
            // Scan ended with openers still unclosed.
            // Rule: c is the column of the most recently opened one that is still unclosed.
            error = true;
            error_col = stack.back().col;
        }

        if (error) {
            std::cout << "ERR " << error_col << "\n";
        } else {
            std::cout << "OK " << max_depth << "\n";
        }
    }

    return 0;
}
