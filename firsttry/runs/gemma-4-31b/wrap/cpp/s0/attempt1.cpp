#include <iostream>
#include <string>
#include <vector>
#include <sstream>

using namespace std;

/**
 * Problem: Word-wrap text to a width W.
 * Rules:
 * 1. W is 1-200, no sign, no leading zero. Otherwise print "ERR".
 * 2. Words are non-space/non-newline runs.
 * 3. Paragraphs are separated by one or more blank lines.
 * 4. Greedy wrap: Words on current line if length <= W.
 * 5. Long words (> W) are split into chunks of W.
 * 6. One empty line between paragraphs.
 */

bool isValidWidth(const string& s, int& w) {
    if (s.empty()) return false;
    if (s.size() > 3) return false;
    if (s[0] == '0') return false;
    if (s[0] < '0' || s[0] > '9') return false;
    for (char c : s) if (c < '0' || c > '9') return false;
    try {
        w = stoi(s);
    } catch (...) {
        return false;
    }
    return (w >= 1 && w <= 200);
}

void process_paragraph(const vector<string>& words, int W) {
    if (words.empty()) return;

    string current_line = "";
    for (const string& word : words) {
        if (word.length() <= (size_t)W) {
            if (current_line.empty()) {
                current_line = word;
            } else {
                if (current_line.length() + 1 + word.length() <= (size_t)W) {
                    current_line += " " + word;
                } else {
                    cout << current_line << "\n";
                    current_line = word;
                }
            }
        } else {
            // Word longer than W
            if (!current_line.empty()) {
                cout << current_line << "\n";
                current_line = "";
            }
            
            string temp = word;
            while (temp.length() > (size_t)W) {
                cout << temp.substr(0, W) << "\n";
                temp = temp.substr(W);
            }
            current_line = temp; // The remainder
        }
    }
    if (!current_line.empty()) {
        cout << current_line << "\n";
    }
}

int main() {
    ios_base::sync_with_stdio(false);
    cin.tie(NULL);

    string width_str;
    if (!(cin >> width_str)) return 0;

    int W;
    if (!isValidWidth(width_str, W)) {
        cout << "ERR" << endl;
        return 0;
    }

    string line;
    getline(cin, line); // consume remaining newline from width line

    bool first_paragraph = true;
    vector<string> paragraph_words;
    bool has_words_in_current_para = false;

    while (getline(cin, line)) {
        stringstream ss(line);
        string word;
        bool line_has_word = false;
        while (ss >> word) {
            paragraph_words.push_back(word);
            line_has_word = true;
            has_words_in_current_para = true;
        }

        if (!line_has_word) {
            if (has_words_in_current_para) {
                if (!first_paragraph) cout << "\n";
                process_paragraph(paragraph_words, W);
                first_paragraph = false;
                paragraph_words.clear();
                has_words_in_current_para = false;
            }
        }
    }

    // Process final paragraph if exists
    if (has_words_in_current_para) {
        if (!first_paragraph) cout << "\n";
        process_paragraph(paragraph_words, W);
    }

    return 0;
}

