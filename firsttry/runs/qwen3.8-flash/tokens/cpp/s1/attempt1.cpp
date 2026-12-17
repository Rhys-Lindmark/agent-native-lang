#include <iostream>
#include <string>
#include <vector>
#include <cctype>

using namespace std;

struct Token {
    string kind;
    string text;
};

bool is_id_start(char c) {
    return (c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z') || c == '_';
}

bool is_id_char(char c) {
    return is_id_start(c) || (c >= '0' && c <= '9');
}

bool is_digit(char c) {
    return c >= '0' && c <= '9';
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    string line;
    while (getline(cin, line)) {
        // Check if line is empty or contains only spaces and tabs
        bool all_ws = true;
        for (char c : line) {
            if (c != ' ' && c != '\t') {
                all_ws = false;
                break;
            }
        }
        if (all_ws) {
            continue;
        }

        vector<Token> tokens;
        int err_col = -1;
        size_t pos = 0;
        size_t len = line.size();

        while (pos < len) {
            char c = line[pos];

            // Skip spaces and tabs
            if (c == ' ' || c == '\t') {
                pos++;
                continue;
            }

            // ID: starts with letter or _
            if (is_id_start(c)) {
                size_t start = pos;
                while (pos < len && is_id_char(line[pos])) {
                    pos++;
                }
                tokens.push_back({"ID", line.substr(start, pos - start)});
                continue;
            }

            // INT: one or more digits
            if (is_digit(c)) {
                size_t start = pos;
                while (pos < len && is_digit(line[pos])) {
                    pos++;
                }
                // If immediately followed by an ASCII letter or _, error at first digit's column
                if (pos < len && (is_id_start(line[pos]))) {
                    err_col = static_cast<int>(start + 1); // 1-based
                    break;
                }
                tokens.push_back({"INT", line.substr(start, pos - start)});
                continue;
            }

            // STR: starts with "
            if (c == '"') {
                size_t start = pos;
                pos++; // skip opening quote
                bool closed = false;
                while (pos < len) {
                    char ch = line[pos];
                    if (ch == '\\') {
                        // backslash must be followed by ", \, n, or t
                        if (pos + 1 >= len) {
                            // Missing closing quote / incomplete escape -> error at opening quote
                            err_col = static_cast<int>(start + 1);
                            break;
                        }
                        char next = line[pos + 1];
                        if (next == '"' || next == '\\' || next == 'n' || next == 't') {
                            pos += 2; // consume backslash and the escaped char
                        } else {
                            // Invalid escape character: error at backslash's column
                            err_col = static_cast<int>(pos + 1);
                            break;
                        }
                    } else if (ch == '"') {
                        // Closing quote found
                        pos++; // include closing quote
                        closed = true;
                        break;
                    } else {
                        pos++;
                    }
                }
                if (err_col != -1) {
                    break;
                }
                if (!closed) {
                    // Missing closing quote: error at opening quote's column
                    err_col = static_cast<int>(start + 1);
                    break;
                }
                tokens.push_back({"STR", line.substr(start, pos - start)});
                continue;
            }

            // OP: longest match among two-char ops, then single-char ops
            bool op_matched = false;

            // Two-character operators
            if (pos + 1 < len) {
                string two = line.substr(pos, 2);
                if (two == "==" || two == "!=" || two == "<=" || two == ">=" || two == "&&" || two == "||") {
                    tokens.push_back({"OP", two});
                    pos += 2;
                    op_matched = true;
                }
            }

            if (!op_matched) {
                // Single-character operators
                if (c == '+' || c == '-' || c == '*' || c == '/' || c == '<' || c == '>' ||
                    c == '=' || c == '!' || c == '(' || c == ')' || c == '{' || c == '}' || c == ';') {
                    tokens.push_back({"OP", string(1, c)});
                    pos++;
                    op_matched = true;
                }
            }

            if (!op_matched) {
                // Any other character is an error at its column
                err_col = static_cast<int>(pos + 1);
                break;
            }
        }

        if (err_col != -1) {
            cout << "ERR " << err_col << "\n";
        } else {
            for (size_t i = 0; i < tokens.size(); i++) {
                if (i > 0) cout << " ";
                cout << tokens[i].kind << ":" << tokens[i].text;
            }
            cout << "\n";
        }
    }

    return 0;
}
