#include <iostream>
#include <string>
#include <vector>

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);

    std::string line;
    while (std::getline(std::cin, line)) {
        if (line.empty()) continue;

        std::vector<std::pair<char, int>> stack; // opener, 1-based column
        int maxDepth = 0;
        bool error = false;
        int errCol = 0;

        for (int i = 0; i < (int)line.size(); ++i) {
            char ch = line[i];
            int col = i + 1;
            char expected = 0;
            switch (ch) {
                case '(': case '[': case '{': case '<':
                    stack.emplace_back(ch, col);
                    if ((int)stack.size() > maxDepth) maxDepth = (int)stack.size();
                    break;
                case ')': expected = '('; goto check_close;
                case ']': expected = '['; goto check_close;
                case '}': expected = '{'; goto check_close;
                case '>': expected = '<'; goto check_close;
                check_close:
                    if (stack.empty() || stack.back().first != expected) {
                        error = true;
                        errCol = col;
                        goto done;
                    }
                    stack.pop_back();
                    break;
                default:
                    break;
            }
        }

        if (!stack.empty()) {
            error = true;
            errCol = stack.back().second;
        }

    done:
        if (error) {
            std::cout << "ERR " << errCol << '\n';
        } else {
            std::cout << "OK " << maxDepth << '\n';
        }
    }

    return 0;
}
