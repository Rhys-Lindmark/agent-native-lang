#include <iostream>
#include <string>
#include <vector>
#include <cctype>
#include <utility>

using namespace std;

enum class TokenKind {
    ID, INT, STR, OP, ERR
};

struct Token {
    TokenKind kind;
    string text;
    size_t column;
};

vector<Token> tokenize_line(const string& line) {
    vector<Token> tokens;
    size_t pos = 0;
    size_t len = line.length();
    size_t line_start = 1; // 1-based column

    while (pos < len) {
        // Skip whitespace
        if (isspace(line[pos])) {
            pos++;
            line_start++;
            continue;
        }

        // Check for end of line
        if (pos >= len) break;

        // Try to match tokens in order of longest to shortest
        size_t max_len = 0;
        TokenKind kind = TokenKind::ERR;
        string text;

        // Check for OP (longest first)
        const string ops[] = {"==", "!=", "<=", ">=", "&&", "||", "+", "-", "*", "/", "<", ">", "=", "!", "(", ")", "{", "}", ";"};
        for (const auto& op : ops) {
            if (line.substr(pos, op.length()) == op) {
                if (op.length() > max_len) {
                    max_len = op.length();
                    kind = TokenKind::OP;
                    text = op;
                }
            }
        }

        // Check for ID
        if (max_len == 0 && (isalpha(line[pos]) || line[pos] == '_')) {
            size_t start = pos;
            pos++;
            while (pos < len && (isalnum(line[pos]) || line[pos] == '_')) {
                pos++;
            }
            max_len = pos - start;
            kind = TokenKind::ID;
            text = line.substr(start, max_len);
        }

        // Check for INT (must not be followed by letter or underscore)
        if (max_len == 0 && isdigit(line[pos])) {
            size_t start = pos;
            pos++;
            while (pos < len && isdigit(line[pos])) {
                pos++;
            }
            if (pos < len && (isalpha(line[pos]) || line[pos] == '_')) {
                tokens.push_back({TokenKind::ERR, to_string(line_start + start), line_start + start});
                return tokens;
            }
            max_len = pos - start;
            kind = TokenKind::INT;
            text = line.substr(start, max_len);
        }

        // Check for STR
        if (max_len == 0 && line[pos] == '"') {
            size_t start = pos;
            pos++;
            bool escaped = false;
            bool valid = true;
            bool closed = false;

            while (pos < len) {
                if (escaped) {
                    if (line[pos] != '"' && line[pos] != '\\' && line[pos] != 'n' && line[pos] != 't') {
                        tokens.push_back({TokenKind::ERR, to_string(line_start + start), line_start + start});
                        return tokens;
                    }
                    escaped = false;
                    pos++;
                } else if (line[pos] == '\\') {
                    escaped = true;
                    pos++;
                } else if (line[pos] == '"') {
                    pos++;
                    closed = true;
                    break;
                } else {
                    pos++;
                }
            }

            if (!closed) {
                tokens.push_back({TokenKind::ERR, to_string(line_start + start), line_start + start});
                return tokens;
            }

            max_len = pos - start;
            kind = TokenKind::STR;
            text = line.substr(start, max_len);
        }

        // Any other character is an error
        if (max_len == 0) {
            tokens.push_back({TokenKind::ERR, to_string(line_start + pos), line_start + pos});
            return tokens;
        }

        // Add the token
        tokens.push_back({kind, text, line_start});
        line_start += max_len;
        pos += max_len;
    }

    return tokens;
}

int main() {
    string line;
    while (getline(cin, line)) {
        // Skip empty lines or lines with only whitespace
        bool all_whitespace = true;
        for (char c : line) {
            if (!isspace(c)) {
                all_whitespace = false;
                break;
            }
        }
        if (all_whitespace) continue;

        auto tokens = tokenize_line(line);
        if (tokens.empty()) continue;

        if (tokens[0].kind == TokenKind::ERR) {
            cout << "ERR " << tokens[0].column << '\n';
        } else {
            bool first = true;
            for (const auto& token : tokens) {
                if (!first) cout << ' ';
                first = false;
                switch (token.kind) {
                    case TokenKind::ID: cout << "ID:" << token.text; break;
                    case TokenKind::INT: cout << "INT:" << token.text; break;
                    case TokenKind::STR: cout << "STR:" << token.text; break;
                    case TokenKind::OP: cout << "OP:" << token.text; break;
                    default: break;
                }
            }
            cout << '\n';
        }
    }
    return 0;
}
