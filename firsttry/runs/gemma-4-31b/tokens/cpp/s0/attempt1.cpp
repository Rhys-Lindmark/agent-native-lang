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
    return (c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z') || (c == '_');
}

bool is_id_cont(char c) {
    return is_id_start(c) || (c >= '0' && c <= '9');
}

bool is_digit(char c) {
    return (c >= '0' && c <= '9');
}

void process_line(const string& line) {
    if (line.empty()) return;
    
    // Skip lines that are empty or contain only spaces and tabs
    bool only_whitespace = true;
    for (char c : line) {
        if (c != ' ' && c != '\t') {
            only_whitespace = false;
            break;
        }
    }
    if (only_whitespace) return;

    vector<Token> tokens;
    int i = 0;
    int n = line.length();

    while (i < n) {
        if (line[i] == ' ' || line[i] == '\t') {
            i++;
            continue;
        }

        int col = i + 1;
        if (is_id_start(line[i])) {
            int start = i;
            while (i < n && is_id_cont(line[i])) i++;
            tokens.push_back({"ID", line.substr(start, i - start)});
        } else if (is_digit(line[i])) {
            int start = i;
            while (i < n && is_digit(line[i])) i++;
            if (i < n && is_id_start(line[i])) {
                cout << "ERR " << col << endl;
                return;
            }
            tokens.push_back({"INT", line.substr(start, i - start)});
        } else if (line[i] == '"') {
            int start = i;
            int current_col = col;
            i++; // skip opening quote
            string content = "\"";
            bool closed = false;
            while (i < n) {
                if (line[i] == '\\') {
                    if (i + 1 < n) {
                        char next = line[i+1];
                        if (next == '"' || next == '\\' || next == 'n' || next == 't') {
                            content += line[i];
                            content += next;
                            i += 2;
                        } else {
                            cout << "ERR " << (i + 1) << endl;
                            return;
                        }
                    } else {
                        // Backslash at end of line is an error
                        cout << "ERR " << (i + 1) << endl;
                        return;
                    }
                } else if (line[i] == '"') {
                    content += '"';
                    closed = true;
                    i++;
                    break;
                } else {
                    content += line[i];
                    i++;
                }
            }
            if (!closed) {
                cout << "ERR " << current_col << endl;
                return;
            }
            tokens.push_back({"STR", content});
        } else {
            // Operators
            string op_text = "";
            if (i + 1 < n) {
                string pair = line.substr(i, 2);
                if (pair == "==" || pair == "!=" || pair == "<=" || pair == ">=" || pair == "&&" || pair == "||") {
                    op_text = pair;
                    i += 2;
                }
            }
            if (op_text == "") {
                char c = line[i];
                string singles = "+-*/<>=!(){};";
                if (singles.find(c) != string::npos) {
                    op_text = string(1, c);
                    i++;
                } else {
                    cout << "ERR " << col << endl;
                    return;
                }
            }
            tokens.push_back({"OP", op_text});
        }
    }

    for (size_t j = 0; j < tokens.size(); ++j) {
        cout << tokens[j].kind << ":" << tokens[j].text << (j == tokens.size() - 1 ? "" : " ");
    }
    cout << endl;
}

int main() {
    ios_base::sync_with_stdio(false);
    cin.tie(NULL);
    string line;
    while (getline(cin, line)) {
        process_line(line);
    }
    return 0;
}
