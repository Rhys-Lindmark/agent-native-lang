#include <iostream>
#include <string>
#include <vector>
#include <cctype>

struct Token {
    std::string kind;
    std::string text;
};

bool isLetterOrUnderscore(char c) {
    return (c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z') || c == '_';
}

bool isDigit(char c) {
    return c >= '0' && c <= '9';
}

bool isLetterDigitOrUnderscore(char c) {
    return isLetterOrUnderscore(c) || isDigit(c);
}

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);

    std::string line;
    while (std::getline(std::cin, line)) {
        // Check if line is empty or contains only spaces and tabs
        bool onlyWhitespace = true;
        for (char c : line) {
            if (c != ' ' && c != '\t') {
                onlyWhitespace = false;
                break;
            }
        }
        if (onlyWhitespace) {
            continue;
        }

        int n = static_cast<int>(line.size());
        int pos = 0;
        std::vector<Token> tokens;
        bool error = false;
        int errCol = -1;

        while (pos < n) {
            char c = line[pos];

            // Skip spaces and tabs
            if (c == ' ' || c == '\t') {
                pos++;
                continue;
            }

            int startCol = pos + 1; // 1-based column

            // ID: starts with letter or underscore
            if (isLetterOrUnderscore(c)) {
                int start = pos;
                pos++;
                while (pos < n && isLetterDigitOrUnderscore(line[pos])) {
                    pos++;
                }
                std::string text = line.substr(start, pos - start);
                tokens.push_back({"ID", text});
                continue;
            }

            // INT: one or more digits
            if (isDigit(c)) {
                int start = pos;
                pos++;
                while (pos < n && isDigit(line[pos])) {
                    pos++;
                }
                // Check if immediately followed by letter or underscore
                if (pos < n && isLetterOrUnderscore(line[pos])) {
                    // Error at the first digit's column
                    error = true;
                    errCol = startCol;
                    break;
                }
                std::string text = line.substr(start, pos - start);
                tokens.push_back({"INT", text});
                continue;
            }

            // STR: starts with "
            if (c == '"') {
                int start = pos;
                pos++; // skip opening quote
                bool closed = false;
                while (pos < n) {
                    char ch = line[pos];
                    if (ch == '\\') {
                        pos++;
                        if (pos >= n) {
                            // Backslash at end of line, no following character
                            error = true;
                            errCol = startCol; // error at opening quote? 
                            // Wait, let me re-read: "any other character after a backslash is an error at the backslash's column"
                            // If there's no character after backslash, it's effectively missing closing quote scenario but with incomplete escape.
                            // Actually, if we hit end of string inside escape, that means no closing quote found.
                            // The spec says: "A missing closing quote is an error at the opening quote's column."
                            // But also: "Inside, a backslash must be followed by one of ", \, n or t (an escape); any other character after a backslash is an error at the backslash's column."
                            // If there's no character at all, it's not really "another character". Let me think...
                            // I think if we reach end of line without finding closing quote, it's a missing closing quote error.
                            // So this case should fall through to the missing closing quote check below.
                            break;
                        }
                        char next = line[pos];
                        if (next == '"' || next == '\\' || next == 'n' || next == 't') {
                            pos++; // consume the escaped character
                        } else {
                            // Invalid escape sequence, error at backslash's column
                            error = true;
                            errCol = pos; // pos was incremented past backslash, so backslash was at pos-1, col = pos-1+1 = pos
                            // Wait: when we entered, pos pointed to backslash. Then pos++ made pos point to next char.
                            // The backslash is at position pos-1 in 0-based, so column is pos-1+1 = pos.
                            errCol = pos; // This is the column of the backslash (1-based)
                            break;
                        }
                    } else if (ch == '"') {
                        pos++; // skip closing quote
                        closed = true;
                        break;
                    } else {
                        pos++;
                    }
                }
                if (!closed) {
                    // Missing closing quote, error at opening quote's column
                    error = true;
                    errCol = startCol;
                    break;
                }
                std::string text = line.substr(start, pos - start);
                tokens.push_back({"STR", text});
                continue;
            }

            // OP: longest match among two-character operators, then single characters
            bool matchedOp = false;

            // Two-character operators
            if (pos + 1 < n) {
                std::string two = line.substr(pos, 2);
                if (two == "==" || two == "!=" || two == "<=" || two == ">=" || two == "&&" || two == "||") {
                    tokens.push_back({"OP", two});
                    pos += 2;
                    matchedOp = true;
                }
            }

            if (!matchedOp) {
                // Single character operators
                if (c == '+' || c == '-' || c == '*' || c == '/' || c == '<' || c == '>' ||
                    c == '=' || c == '!' || c == '(' || c == ')' || c == '{' || c == '}' ||
                    c == ';') {
                    std::string text(1, c);
                    tokens.push_back({"OP", text});
                    pos++;
                    matchedOp = true;
                }
            }

            if (!matchedOp) {
                // Any other character is an error at its column
                error = true;
                errCol = startCol;
                break;
            }
        }

        if (error) {
            std::cout << "ERR " << errCol << "\n";
        } else {
            for (size_t i = 0; i < tokens.size(); i++) {
                if (i > 0) std::cout << " ";
                std::cout << tokens[i].kind << ":" << tokens[i].text;
            }
            std::cout << "\n";
        }
    }

    return 0;
}
