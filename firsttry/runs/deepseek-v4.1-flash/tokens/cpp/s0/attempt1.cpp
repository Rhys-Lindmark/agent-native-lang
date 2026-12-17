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
        bool blank = true;
        for (char c : line) {
            if (c != ' ' && c != '\t') { blank = false; break; }
        }
        if (blank) continue;

        std::vector<std::string> tokens;
        bool error = false;
        int errCol = 0;
        size_t i = 0;
        size_t n = line.size();

        while (i < n) {
            char c = line[i];
            if (c == ' ' || c == '\t') { ++i; continue; }

            size_t col = i + 1;

            // ID
            if (std::isalpha((unsigned char)c) || c == '_') {
                size_t start = i;
                ++i;
                while (i < n && (std::isalnum((unsigned char)line[i]) || line[i] == '_')) ++i;
                tokens.push_back("ID:" + line.substr(start, i - start));
                continue;
            }

            // INT
            if (std::isdigit((unsigned char)c)) {
                size_t start = i;
                while (i < n && std::isdigit((unsigned char)line[i])) ++i;
                // Check following char
                if (i < n && (std::isalpha((unsigned char)line[i]) || line[i] == '_')) {
                    error = true;
                    errCol = (int)col;
                    break;
                }
                tokens.push_back("INT:" + line.substr(start, i - start));
                continue;
            }

            // STR
            if (c == '"') {
                size_t start = i;
                ++i;
                bool closed = false;
                bool strErr = false;
                while (i < n) {
                    char ch = line[i];
                    if (ch == '\\') {
                        if (i + 1 >= n) {
                            // backslash at end, error at backslash column
                            error = true;
                            errCol = (int)(i + 1);
                            strErr = true;
                            break;
                        }
                        char nx = line[i + 1];
                        if (nx == '"' || nx == '\\' || nx == 'n' || nx == 't') {
                            i += 2;
                        } else {
                            error = true;
                            errCol = (int)(i + 1);
                            strErr = true;
                            break;
                        }
                    } else if (ch == '"') {
                        ++i;
                        closed = true;
                        break;
                    } else {
                        ++i;
                    }
                }
                if (strErr) break;
                if (!closed) {
                    error = true;
                    errCol = (int)col;
                    break;
                }
                tokens.push_back("STR:" + line.substr(start, i - start));
                continue;
            }

            // OP
            {
                // Try two-char ops first
                if (i + 1 < n) {
                    std::string two = line.substr(i, 2);
                    if (two == "==" || two == "!=" || two == "<=" || two == ">=" ||
                        two == "&&" || two == "||") {
                        tokens.push_back("OP:" + two);
                        i += 2;
                        continue;
                    }
                }
                std::string single(1, c);
                if (single == "+" || single == "-" || single == "*" || single == "/" ||
                    single == "<" || single == ">" || single == "=" || single == "!" ||
                    single == "(" || single == ")" || single == "{" || single == "}" ||
                    single == ";") {
                    tokens.push_back("OP:" + single);
                    ++i;
                    continue;
                }
            }

            // Any other character
            error = true;
            errCol = (int)col;
            break;
        }

        if (error) {
            std::cout << "ERR " << errCol << "\n";
        } else {
            for (size_t k = 0; k < tokens.size(); ++k) {
                if (k) std::cout << ' ';
                std::cout << tokens[k];
            }
            std::cout << "\n";
        }
    }

    return 0;
}
