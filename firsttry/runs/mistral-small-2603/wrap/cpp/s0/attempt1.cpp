#include <iostream>
#include <string>
#include <vector>
#include <algorithm>

using namespace std;

bool is_word_char(char c) {
    return c != ' ' && c != '\n';
}

void process_paragraph(const vector<string>& lines, int W) {
    string current_line;
    bool first_word = true;

    for (const string& line : lines) {
        size_t start = 0;
        while (start < line.size()) {
            // Skip spaces
            while (start < line.size() && line[start] == ' ') {
                start++;
            }
            if (start >= line.size()) break;

            // Find word end
            size_t end = start;
            while (end < line.size() && is_word_char(line[end])) {
                end++;
            }

            string word = line.substr(start, end - start);
            start = end;

            if (word.empty()) continue;

            if (current_line.empty()) {
                // First word in line
                if (word.size() > W) {
                    // Handle long word
                    size_t pos = 0;
                    while (pos < word.size()) {
                        size_t chunk_size = min(word.size() - pos, static_cast<size_t>(W));
                        cout << word.substr(pos, chunk_size) << '\n';
                        pos += chunk_size;
                    }
                    continue;
                } else {
                    current_line = word;
                }
            } else {
                // Check if we can add to current line
                if (current_line.size() + 1 + word.size() <= W) {
                    current_line += ' ' + word;
                } else {
                    // Need new line
                    cout << current_line << '\n';
                    if (word.size() > W) {
                        // Handle long word
                        size_t pos = 0;
                        while (pos < word.size()) {
                            size_t chunk_size = min(word.size() - pos, static_cast<size_t>(W));
                            cout << word.substr(pos, chunk_size) << '\n';
                            pos += chunk_size;
                        }
                        current_line.clear();
                    } else {
                        current_line = word;
                    }
                }
            }
        }
    }

    if (!current_line.empty()) {
        cout << current_line << '\n';
    }
}

int main() {
    string width_str;
    if (!getline(cin, width_str)) {
        cout << "ERR\n";
        return 0;
    }

    int W;
    try {
        W = stoi(width_str);
    } catch (...) {
        cout << "ERR\n";
        return 0;
    }

    if (W < 1 || W > 200) {
        cout << "ERR\n";
        return 0;
    }

    vector<string> paragraph_lines;
    string line;
    bool in_paragraph = false;

    while (getline(cin, line)) {
        bool has_word = false;
        for (char c : line) {
            if (is_word_char(c)) {
                has_word = true;
                break;
            }
        }

        if (has_word) {
            paragraph_lines.push_back(line);
            in_paragraph = true;
        } else {
            if (in_paragraph) {
                // End of paragraph
                process_paragraph(paragraph_lines, W);
                paragraph_lines.clear();
                in_paragraph = false;
                cout << '\n';
            }
        }
    }

    // Process last paragraph if any
    if (in_paragraph) {
        process_paragraph(paragraph_lines, W);
    }

    return 0;
}
