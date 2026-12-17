#include <iostream>
#include <string>
#include <vector>
#include <map>
#include <set>
#include <algorithm>

using namespace std;

string trim(const string& s) {
    size_t first = s.find_first_not_of(" \t");
    if (first == string::npos) return "";
    size_t last = s.find_last_not_of(" \t");
    return s.substr(first, (last - first + 1));
}

bool isValidName(const string& s) {
    if (s.empty()) return false;
    for (char c : s) {
        if (!((c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z') || 
              (c >= '0' && c <= '9') || c == '_' || c == '.' || c == '-')) {
            return false;
        }
    }
    return true;
}

int main() {
    ios_base::sync_with_stdio(false);
    cin.tie(NULL);

    string line;
    map<string, map<string, string>> config;
    string current_section = "";
    int line_num = 0;
    bool queries_started = false;

    while (getline(cin, line)) {
        line_num++;
        if (!queries_started) {
            if (line == "---") {
                queries_started = true;
                continue;
            }

            string trimmed = trim(line);
            if (trimmed.empty()) continue;
            if (trimmed[0] == ';' || trimmed[0] == '#') continue;

            if (trimmed.front() == '[' && trimmed.back() == ']') {
                string sec_name = trim(trimmed.substr(1, trimmed.size() - 2));
                if (!isValidName(sec_name)) {
                    cout << "ERR " << line_num << endl;
                    return 0;
                }
                current_section = sec_name;
            } else {
                size_t eq_pos = trimmed.find('=');
                if (eq_pos == string::npos) {
                    cout << "ERR " << line_num << endl;
                    return 0;
                }
                if (current_section.empty()) {
                    cout << "ERR " << line_num << endl;
                    return 0;
                }
                string key = trim(trimmed.substr(0, eq_pos));
                string val = trim(trimmed.substr(eq_pos + 1));
                if (!isValidName(key)) {
                    cout << "ERR " << line_num << endl;
                    return 0;
                }
                config[current_section][key] = val;
            }
        } else {
            // Handle queries
            if (line.empty()) continue;
            vector<string> tokens;
            string token;
            size_t pos = 0;
            while (pos < line.size()) {
                while (pos < line.size() && line[pos] == ' ') pos++;
                if (pos >= line.size()) break;
                size_t start = pos;
                while (pos < line.size() && line[pos] != ' ') pos++;
                tokens.push_back(line.substr(start, pos - start));
            }

            if (tokens.empty()) continue;

            if (tokens[0] == "GET") {
                if (tokens.size() >= 3) {
                    string s = tokens[1];
                    string k = tokens[2];
                    if (config.count(s) && config[s].count(k)) {
                        cout << config[s][k] << "\n";
                    } else {
                        cout << "MISSING\n";
                    }
                }
            } else if (tokens[0] == "KEYS") {
                if (tokens.size() >= 2) {
                    string s = tokens[1];
                    if (config.count(s)) {
                        if (config[s].empty()) {
                            cout << "(none)\n";
                        } else {
                            bool first = true;
                            for (auto const& [key, val] : config[s]) {
                                if (!first) cout << " ";
                                cout << key;
                                first = false;
                            }
                            cout << "\n";
                        }
                    } else {
                        cout << "MISSING\n";
                    }
                }
            }
        }
    }

    return 0;
}
