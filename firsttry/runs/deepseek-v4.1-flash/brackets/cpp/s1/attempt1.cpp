#include <iostream>
#include <string>
#include <vector>

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);

    std::string line;
    while (std::getline(std::cin, line)) {
        if (line.empty()) continue;

        std::vector<std::pair<char, int>> stack; // opener, column (1-based)
        int depth = 0;
        int maxDepth = 0;
        bool err = false;
        int errCol = 0;

        for (int i = 0; i < (int)line.size(); ++i) {
            char ch = line[i];
            int col = i + 1;

            if (ch == '(' || ch == '[' || ch == '{' || ch == '<') {
                stack.push_back({ch, col});
                if ((int)stack.size() > maxDepth) maxDepth = (int)stack.size();
            } else if (ch == ')' || ch == ']' || ch == '}' || ch == '>') {
                char expected = 0;
                switch (ch) {
                    case ')': expected = '('; break;
                    case ']': expected = '['; break;
                    case '}': expected = '{'; break;
                    case '>': expected = '<'; break;
                }
                if (stack.empty() || stack.back().first != expected) {
                    err = true;
                    errCol = col;
                    break;
                }
                stack.pop_back();
            }
        }

        if (!err && !stack.empty()) {
            err = true;
            errCol = stack.back().second;
        }

        if (err) {
            std::cout << "ERR " << errCol << "\n";
        } else {
            std::cout << "OK " << maxDepth << "\n";
        }
    }

    return 0;
}
