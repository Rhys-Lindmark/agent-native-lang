#include <iostream>
#include <string>
#include <vector>
#include <stack>

/**
 * Problem: Bracket Balance Checker
 * Pairs: (), [], {}, <>
 * 
 * Logic:
 * 1. Use a stack to keep track of opening brackets and their 1-based columns.
 * 2. If a closing bracket is encountered:
 *    - If stack is empty or it doesn't match the top of the stack, it's an error at the current column.
 * 3. If the end of the line is reached and the stack is not empty, it's an error at the column of the last opened bracket.
 * 4. Max depth is the maximum size the stack reached during the process.
 */

struct Bracket {
    char type;
    int col;
};

bool is_opening(char c) {
    return c == '(' || c == '[' || c == '{' || c == '<';
}

bool is_closing(char c) {
    return c == ')' || c == ']' || c == '}' || c == '>';
}

char get_matching_open(char c) {
    if (c == ')') return '(';
    if (c == ']') return '[';
    if (c == '}') return '{';
    if (c == '>') return '<';
    return '\0';
}

void solve() {
    std::string line;
    while (std::getline(std::cin, line)) {
        if (line.empty()) continue;

        std::stack<Bracket> s;
        int max_depth = 0;
        bool error_found = false;
        int error_col = -1;

        for (int i = 0; i < (int)line.length(); ++i) {
            char c = line[i];
            int col = i + 1;

            if (is_opening(c)) {
                s.push({c, col});
                if ((int)s.size() > max_depth) {
                    max_depth = (int)s.size();
                }
            } else if (is_closing(c)) {
                if (s.empty() || s.top().type != get_matching_open(c)) {
                    error_found = true;
                    error_col = col;
                    break;
                } else {
                    s.pop();
                }
            }
        }

        if (!error_found && !s.empty()) {
            error_found = true;
            error_col = s.top().col;
        }

        if (error_found) {
            std::cout << "ERR " << error_col << "\n";
        } else {
            std::cout << "OK " << max_depth << "\n";
        }
    }
}

int main() {
    // Optimize I/O
    std::ios_base::sync_with_stdio(false);
    std::cin.tie(NULL);

    solve();

    return 0;
}
