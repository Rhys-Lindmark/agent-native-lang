#include <iostream>
#include <string>
#include <cctype>
using namespace std;

bool is_valid_encoding(const string& s) {
    if (s.empty()) return true;
    size_t i = 0;
    while (i < s.size()) {
        // Parse count
        if (i >= s.size() || !isdigit(s[i])) return false;
        size_t start = i;
        while (i < s.size() && isdigit(s[i])) ++i;
        if (i == start) return false; // no digits
        if (i > start && s[start] == '0') return false; // leading zero
        int count = stoi(s.substr(start, i - start));
        if (count < 1) return false;

        // Parse char
        if (i >= s.size()) return false; // missing char
        char c = s[i++];
        if (!isalpha(c)) return false;
    }
    return true;
}

string run_length_encode(const string& s) {
    string result;
    if (s.empty()) return result;

    char current = s[0];
    int count = 1;
    for (size_t i = 1; i < s.size(); ++i) {
        if (s[i] == current) {
            ++count;
        } else {
            result += to_string(count) + current;
            current = s[i];
            count = 1;
        }
    }
    result += to_string(count) + current;
    return result;
}

string run_length_decode(const string& s) {
    if (!is_valid_encoding(s)) return "ERR";

    string result;
    size_t i = 0;
    while (i < s.size()) {
        size_t start = i;
        while (i < s.size() && isdigit(s[i])) ++i;
        int count = stoi(s.substr(start, i - start));
        if (i >= s.size()) return "ERR"; // missing char
        char c = s[i++];
        result.append(count, c);
    }
    return result;
}

int main() {
    string line;
    while (getline(cin, line)) {
        if (line.empty()) continue;

        size_t space_pos = line.find(' ');
        if (space_pos == string::npos) continue;

        char cmd = line[0];
        string arg = line.substr(space_pos + 1);

        if (cmd == 'E') {
            cout << run_length_encode(arg) << '\n';
        } else if (cmd == 'D') {
            cout << run_length_decode(arg) << '\n';
        }
    }
    return 0;
}
