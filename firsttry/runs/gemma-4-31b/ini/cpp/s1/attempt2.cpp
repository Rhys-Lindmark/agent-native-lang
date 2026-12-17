#include <iostream>
#include <string>
#include <vector>
#include <map>
#include <algorithm>

using namespace std;

string trim(const string& s) {
    size_t first = s.find_first_not_of(" \t");
    if (first == string::npos) return "";
    size_t last = s.find_last_not_of(" \t");
    return s.substr(first, (last - first + 1));
}

bool is_valid_name(const string& s) {
    if (s.empty()) return false;
    for (char c : s) {
        if (!((c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z') || (c >= '0' && c <= '9') || 
              c == '_' || c == '.' || c == '-')) {
            return false;
        }
    }
    return true;
}

int main() {
    ios_base::sync_with_stdio(false);
    cin.tie(NULL);

    string line;
    int line_num = 0;
    bool parsing_config = true;
    map<string, map<string, string>> config;
    string current_section = "";

    while (getline(cin, line)) {
        line_num++;
        
        if (parsing_config) {
            if (line == "---") {
                parsing_config = false;
                continue;
            }

            string trimmed = trim(line);
            if (trimmed.empty()) continue;
            if (trimmed[0] == ';' || trimmed[0] == '#') continue;

            if (trimmed[0] == '[' && trimmed.back() == ']') {
                string sec_name = trim(trimmed.substr(1, trimmed.size() - 2));
                if (!is_valid_name(sec_name)) {
                    cout << "ERR " << line_num << "\n";
                    return 0;
                }
                current_section = sec_name;
                if (config.find(current_section) == config.end()) {
                    config[current_section] = map<string, string>();
                }
            } else {
                size_t eq_pos = trimmed.find('=');
                if (eq_pos == string::npos) {
                    cout << "ERR " << line_num << "\n";
                    return 0;
                }
                string key = trim(trimmed.substr(0, eq_pos));
                string val = trim(trimmed.substr(eq_pos + 1));
                if (!is_valid_name(key) || current_section == "") {
                    cout << "ERR " << line_num << "\n";
                    return 0;
                }
                config[current_section][key] = val;
            }
        } else {
            // Process queries
            if (line.empty()) continue;
            
            size_t space1 = line.find(' ');
            if (space1 == string::npos) continue;
            string cmd = line.substr(0, space1);
            
            if (cmd == "GET") {
                size_t space2 = line.find(' ', space1 + 1);
                if (space2 == string::npos) continue;
                string sec = line.substr(space1 + 1, space2 - space1 - 1);
                string key = line.substr(space2 + 1);
                if (config.count(sec) && config[sec].count(key)) {
                    cout << config[sec][key] << "\n";
                } else {
                    cout << "MISSING\n";
                }
            } else if (cmd == "KEYS") {
                string sec = line.substr(space1 + 1);
                if (config.count(sec)) {
                    if (config[sec].empty()) {
                        cout << "(none)\n";
                    } else {
                        vector<string> keys;
                        for (auto const& [k, v] : config[sec]) keys.push_back(k);
                        sort(keys.begin(), keys.end());
                        for (size_t i = 0; i < keys.size(); ++i) {
                            cout << keys[i] << (i == keys.size() - 1 ? "" : " ");
                        }
                        cout << "\n";
                    }
                } else {
                    cout << "MISSING\n";
                }
            }
        }
    }

    return 0;
}
