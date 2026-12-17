#include <iostream>
#include <string>
#include <vector>
#include <sstream>

using namespace std;

int main() {
    ios_base::sync_with_stdio(false);
    cin.tie(NULL);

    string width_str;
    if (!(cin >> width_str)) return 0;

    bool valid = true;
    if (width_str.empty()) valid = false;
    else {
        if (width_str.size() > 1 && width_str[0] == '0') valid = false;
        for (char c : width_str) if (!isdigit(c)) valid = false;
    }

    if (!valid) {
        cout << "ERR" << endl;
        return 0;
    }

    int W = stoi(width_str);
    if (W < 1 || W > 200) {
        cout << "ERR" << endl;
        return 0;
    }

    string dummy;
    getline(cin, dummy);

    string line;
    bool first_paragraph = true;
    bool in_paragraph = false;
    string current_line = "";

    while (getline(cin, line)) {
        bool has_word = false;
        for (char c : line) if (!isspace((unsigned char)c)) { has_word = true; break; }

        if (has_word) {
            if (!first_paragraph && !in_paragraph) {
                if (!current_line.empty()) { cout << current_line << "\n"; current_line = ""; }
                cout << "\n";
            }
            first_paragraph = false;
            in_paragraph = true;

            stringstream ss(line);
            string word;
            while (ss >> word) {
                if (current_line.empty()) {
                    if (word.length() <= (size_t)W) {
                        current_line = word;
                    } else {
                        size_t pos = 0;
                        while (pos + W <= word.length()) {
                            cout << word.substr(pos, W) << "\n";
                            pos += W;
                        }
                        current_line = word.substr(pos);
                    }
                } else {
                    if (current_line.length() + 1 + word.length() <= (size_t)W) {
                        current_line += " " + word;
                    } else {
                        cout << current_line << "\n";
                        current_line = "";
                        // Re-process the word since the line is now empty
                        if (word.length() <= (size_t)W) {
                            current_line = word;
                        } else {
                            size_t pos = 0;
                            while (pos + W <= word.length()) {
                                cout << word.substr(pos, W) << "\n";
                                pos += W;
                            }
                            current_line = word.substr(pos);
                        }
                    }
                }
            }
        } else {
            if (!current_line.empty()) {
                cout << current_line << "\n";
                current_line = "";
            }
            in_paragraph = false;
        }
    }
    if (!current_line.empty()) cout << current_line << "\n";

    return 0;
}

