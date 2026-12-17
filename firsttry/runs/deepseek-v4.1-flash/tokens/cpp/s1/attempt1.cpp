#include <iostream>
#include <string>
#include <vector>
#include <cctype>

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);

    std::string line;
    while (std::getline(std::cin, line)) {
        // Skip empty or whitespace-only lines
        bool allSpace = true;
        for (char c : line) {
            if (c != ' ' && c != '\t') { allSpace = false; break; }
        }
        if (allSpace) continue;

        std::vector<std::string> tokens;
        size_t i = 0;
        size_t n = line.size();
        bool error = false;
        size_t errCol = 0;

        while (i < n) {
            char c = line[i];
            if (c == ' ' || c == '\t') { i++; continue; }

            size_t col = i + 1; // 1-based

            if (std::isalpha(static_cast<unsigned char>(c)) || c == '_') {
                size_t start = i;
                i++;
                while (i < n && (std::isalnum(static_cast<unsigned char>(line[i])) || line[i] == '_')) {
                    i++;
                }
                tokens.push_back("ID:" + line.substr(start, i - start));
            } else if (std::isdigit(static_cast<unsigned char>(c))) {
                size_t start = i;
                while (i < n && std::isdigit(static_cast<unsigned char>(line[i]))) {
                    i++;
                }
                if (i < n && (std::isalpha(static_cast<unsigned char>(line[i])) || line[i] == '_')) {
                    error = true;
                    errCol = col;
                    break;
                }
                tokens.push_back("INT:" + line.substr(start, i - start));
            } else if (c == '"') {
                size_t start = i;
                i++;
                bool closed = false;
                bool bad = false;
                while (i < n) {
                    char ch = line[i];
                    if (ch == '\\') {
                        if (i + 1 >= n) {
                            // backslash at end without following char -> error at backslash column
                            bad = true;
                            errCol = i + 1;
                            break;
                        }
                        char next = line[i + 1];
                        if (next == '"' || next == '\\' || next == 'n' || next == 't') {
                            i += 2;
                        } else {
                            bad = true;
                            errCol = i + 1;
                            break;
                        }
                    } else if (ch == '"') {
                        i++;
                        closed = true;
                        break;
                    } else {
                        i++;
                    }
                }
                if (bad) { error = true; break; }
                if (!closed) {
                    error = true;
                    errCol = col;
                    break;
                }
                tokens.push_back("STR:" + line.substr(start, i - start));
            } else {
                // Try operators
                bool matched = false;
                if (i + 1 < n) {
                    std::string two = line.substr(i, 2);
                    if (two == "==" || two == "!=" || two == "<=" || two == ">=" ||
                        two == "&&" || two == "||") {
                        tokens.push_back("OP:" + two);
                        i += 2;
                        matched = true;
                    }
                }
                if (!matched) {
                    std::string singles = "+-*/<>=!(){};";
                    if (singles.find(c) != std::string::npos) {
                        tokens.push_back(std::string("OP:") + c);
                        i++;
                        matched = true;
                    }
                }
                if (!matched) {
                    error = true;
                    errCol = col;
                    break;
                }
            }
        }

        if (error) {
            std::cout << "ERR " << errCol << "\n";
        } else {
            for (size_t k = 0; k < tokens.size(); k++) {
                if (k > 0) std::cout << ' ';
                std::cout << tokens[k];
            }
            std::cout << "\n";
        }
    }

    return 0;
}
