#include <iostream>
#include <string>
#include <vector>
#include <algorithm>

using namespace std;

bool is_letter(char c) {
    return (c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z') || c == '_';
}

bool is_digit(char c) {
    return c >= '0' && c <= '9';
}

bool is_space(char c) {
    return c == ' ' || c == '\t';
}

struct Token {
    string kind;
    string text;
};

void process_line(const string& line) {
    if (line.empty()) return;
    
    bool only_ws = true;
    for (char c : line) if (!is_space(c)) only_ws = false;
    if (only_ws) return;

    vector<Token> tokens;
    int i = 0;
    int n = line.length();

    while (i < n) {
        if (is_space(line[i])) {
            i++;
            continue;
        }

        int col = i + 1;
        if (is_letter(line[i])) {
            int start = i;
            while (i < n && (is_letter(line[i]) || is_digit(line[i]))) {
                i++;
            }
            tokens.push_back({"ID", line.substr(start, i - start)});
        } else if (is_digit(line[i])) {
            int start = i;
            while (i < n && is_digit(line[i])) {
                i++;
            }
            if (i < n && (is_letter(line[i]))) {
                cout << "ERR " << col << "\n";
                return;
            }
            tokens.push_back({"INT", line.substr(start, i - start)});
        } else if (line[i] == '"') {
            int start = i;
            int current = i;
            bool closed = false;
            while (current < n) {
                if (line[current] == '"') {
                    closed = true;
                    current++;
                    break;
                } else if (line[current] == '\\') {
                    current++;
                    if (current >= n) break;
                    char next = line[current];
                    if (next == '"' || next == '\\' || next == 'n' || next == 't') {
                        current++;
                    } else {
                        cout << "ERR " << (current) << "\n"; // error at the backslash's column
                        // Wait, the prompt says "error at the backslash's column". 
                        // The backslash is at index 'current-1' if we just incremented.
                        // Let's refine the logic.
                    }
                } else {
                    current++;
                }
            }
            // Re-evaluating the backslash error logic for precision:
        } else {
            // OP or Error
        }
    }
}

// Redoing the loop with a cleaner structure to handle the specific error requirements
void solve() {
    string line;
    while (getline(cin, line)) {
        bool only_ws = true;
        for (char c : line) if (!is_space(c)) only_ws = false;
        if (line.empty() || only_ws) continue;

        vector<Token> tokens;
        bool error_found = false;
        int i = 0;
        int n = line.length();

        while (i < n) {
            if (is_space(line[i])) {
                i++;
                continue;
            }

            int col = i + 1;
            if (is_letter(line[i])) {
                int start = i;
                while (i < n && (is_letter(line[i]) || is_digit(line[i]))) i++;
                tokens.push_back({"ID", line.substr(start, i - start)});
            } else if (is_digit(line[i])) {
                int start = i;
                while (i < n && is_digit(line[i])) i++;
                if (i < n && is_letter(line[i])) {
                    cout << "ERR " << col << "\n";
                    error_found = true; break;
                }
                tokens.push_back({"INT", line.substr(start, i - start)});
            } else if (line[i] == '"') {
                int start = i;
                i++; // skip opening "
                while (i < n && line[i] != '"') {
                    if (line[i] == '\\') {
                        int bs_col = i + 1;
                        i++;
                        if (i >= n || !(line[i] == '"' || line[i] == '\\' || line[i] == 'n' || line[i] == 't')) {
                            cout << "ERR " << bs_col << "\n";
                            error_found = true; break;
                        }
                        i++;
                    } else {
                        i++;
                    }
                }
                if (error_found) break;
                if (i >= n) {
                    cout << "ERR " << col << "\n";
                    error_found = true; break;
                }
                i++; // skip closing "
                tokens.push_back({"STR", line.substr(start, i - start)});
            } else {
                // OP logic
                string op_text = "";
                if (i + 1 < n) {
                    string two = line.substr(i, 2);
                    if (two == "==" || two == "!=" || two == "<=" || two == ">=" || two == "&&" || two == "||") {
                        op_text = two;
                        i += 2;
                    }
                }
                if (op_text == "") {
                    char c = line[i];
                    string singles = "+-*/<>=!(){};";
                    if (singles.find(c) != string::npos) {
                        op_text = string(1, c);
                        i += 1;
                    }
                }
                if (op_text == "") {
                    cout << "ERR " << col << "\n";
                    error_found = true; break;
                }
                tokens.push_back({"OP", op_text});
            }
        }

        if (!error_found) {
            for (int j = 0; j < tokens.size(); ++j) {
                cout << tokens[j].kind << ":" << tokens[j].text << (j == tokens.size() - 1 ? "" : " ");
            }
            cout << "\n";
        }
    }
}

int main() {
    ios_base::sync_with_stdio(false);
    cin.tie(NULL);
    solve();
    return 0;
}

