#include <iostream>
#include <string>
#include <vector>
#include <cctype>

using namespace std;

enum class TokenKind {
    ID, INT, STR, OP, ERR
};

struct Token {
    TokenKind kind;
    string text;
    size_t col;
};

vector<Token> tokenize_line(const string& line) {
    vector<Token> tokens;
    size_t pos = 0;
    size_t col = 1;

    while (pos < line.size()) {
        if (isspace(line[pos])) {
            if (line[pos] == ' ' || line[pos] == '\t') {
                col++;
                pos++;
                continue;
            }
            // Shouldn't happen as we check \s earlier, but just in case
            pos++;
            col++;
            continue;
        }

        if (isalpha(line[pos]) || line[pos] == '_') {
            size_t start = pos;
            col += pos - start;
            pos++;
            while (pos < line.size() && (isalnum(line[pos]) || line[pos] == '_')) {
                pos++;
            }
            tokens.push_back({TokenKind::ID, line.substr(start, pos - start), col - (pos - start) + 1});
            continue;
        }

        if (isdigit(line[pos])) {
            size_t start = pos;
            col += pos - start;
            pos++;
            while (pos < line.size() && isdigit(line[pos])) {
                pos++;
            }
            // Check if followed by letter or underscore -> error
            if (pos < line.size() && (isalpha(line[pos]) || line[pos] == '_')) {
                tokens.push_back({TokenKind::ERR, "", col});
                return tokens;
            }
            tokens.push_back({TokenKind::INT, line.substr(start, pos - start), col - (pos - start) + 1});
            continue;
        }

        if (line[pos] == '"') {
            size_t start = pos;
            pos++;
            col++;
            string str;
            str += '"';
            bool escaped = false;
            bool error = false;

            while (pos < line.size()) {
                if (escaped) {
                    char c = line[pos];
                    if (c == '"' || c == '\\' || c == 'n' || c == 't') {
                        str += '\\';
                        str += c;
                        pos++;
                        col += 2;
                    } else {
                        tokens.push_back({TokenKind::ERR, "", col - 1}); // error at backslash
                        return tokens;
                    }
                    escaped = false;
                } else {
                    if (line[pos] == '\\') {
                        escaped = true;
                        pos++;
                        col++;
                    } else if (line[pos] == '"') {
                        str += '"';
                        pos++;
                        col++;
                        tokens.push_back({TokenKind::STR, str, col - str.size()});
                        break;
                    } else {
                        str += line[pos];
                        pos++;
                        col++;
                    }
                }
            }

            if (pos >= line.size() && escaped) {
                tokens.push_back({TokenKind::ERR, "", col - 1}); // error at last backslash
                return tokens;
            }
            if (pos >= line.size()) {
                tokens.push_back({TokenKind::ERR, "", col - str.size() + 1}); // error at opening quote
                return tokens;
            }
            continue;
        }

        // Check for multi-character operators first
        if (pos + 1 < line.size()) {
            string op2 = line.substr(pos, 2);
            if (op2 == "==" || op2 == "!=" || op2 == "<=" || op2 == ">=" || op2 == "&&" || op2 == "||") {
                tokens.push_back({TokenKind::OP, op2, col});
                pos += 2;
                col += 2;
                continue;
            }
        }

        // Single character operators
        string single_ops = "+-*/<>=!(){};";
        if (single_ops.find(line[pos]) != string::npos) {
            tokens.push_back({TokenKind::OP, string(1, line[pos]), col});
            pos++;
            col++;
            continue;
        }

        // Any other character is an error
        tokens.push_back({TokenKind::ERR, "", col});
        return tokens;
    }

    return tokens;
}

string kind_to_string(TokenKind kind) {
    switch (kind) {
        case TokenKind::ID: return "ID";
        case TokenKind::INT: return "INT";
        case TokenKind::STR: return "STR";
        case TokenKind::OP: return "OP";
        case TokenKind::ERR: return "ERR";
    }
    return "";
}

int main() {
    string line;
    while (getline(cin, line)) {
        // Skip empty lines or lines with only spaces/tabs
        bool only_spaces = true;
        for (char c : line) {
            if (!isspace(c)) {
                only_spaces = false;
                break;
            }
        }
        if (only_spaces) {
            continue;
        }

        vector<Token> tokens = tokenize_line(line);

        if (tokens.empty()) {
            continue;
        }

        Token first = tokens[0];
        if (first.kind == TokenKind::ERR) {
            cout << "ERR " << first.col << endl;
        } else {
            for (size_t i = 0; i < tokens.size(); i++) {
                if (i > 0) {
                    cout << " ";
                }
                cout << kind_to_string(tokens[i].kind) << ":" << tokens[i].text;
            }
            cout << endl;
        }
    }
    return 0;
}
