#include <iostream>
#include <string>
#include <vector>
#include <map>
#include <algorithm>
#include <cctype>
#include <sstream>

using namespace std;

bool is_valid_name(const string& s) {
    if (s.empty()) return false;
    for (char c : s) {
        if (!(isalnum(c) || c == '_' || c == '.' || c == '-')) {
            return false;
        }
    }
    return true;
}

string trim(const string& s) {
    size_t start = s.find_first_not_of(" \t");
    if (start == string::npos) return "";
    size_t end = s.find_last_not_of(" \t");
    return s.substr(start, end - start + 1);
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    map<string, map<string, string>> config;
    string current_section;
    bool in_query = false;
    int line_num = 0;
    bool invalid = false;

    string line;
    while (getline(cin, line)) {
        line_num++;
        string trimmed = trim(line);

        // Check for section separator
        if (trimmed == "---") {
            in_query = true;
            continue;
        }

        if (in_query) {
            // Process query
            istringstream iss(trimmed);
            string cmd, section, key;
            if (iss >> cmd) {
                if (cmd == "GET") {
                    if (iss >> section >> key) {
                        if (config.count(section) && config[section].count(key)) {
                            cout << config[section][key] << '\n';
                        } else {
                            cout << "MISSING\n";
                        }
                    }
                } else if (cmd == "KEYS") {
                    if (iss >> section) {
                        if (config.count(section)) {
                            const auto& keys = config[section];
                            if (keys.empty()) {
                                cout << "(none)\n";
                            } else {
                                vector<string> sorted_keys;
                                for (const auto& [k, _] : keys) {
                                    sorted_keys.push_back(k);
                                }
                                sort(sorted_keys.begin(), sorted_keys.end());
                                for (size_t i = 0; i < sorted_keys.size(); ++i) {
                                    if (i != 0) cout << ' ';
                                    cout << sorted_keys[i];
                                }
                                cout << '\n';
                            }
                        } else {
                            cout << "MISSING\n";
                        }
                    }
                }
            }
        } else {
            // Process config
            if (trimmed.empty()) {
                continue;
            }
            if (trimmed[0] == ';' || trimmed[0] == '#') {
                continue;
            }

            if (trimmed[0] == '[' && trimmed.back() == ']') {
                string section_name = trim(trimmed.substr(1, trimmed.size() - 2));
                if (!is_valid_name(section_name)) {
                    invalid = true;
                    break;
                }
                current_section = section_name;
            } else {
                size_t eq_pos = trimmed.find('=');
                if (eq_pos == string::npos) {
                    invalid = true;
                    break;
                }

                string key = trim(trimmed.substr(0, eq_pos));
                string value = trim(trimmed.substr(eq_pos + 1));

                if (!is_valid_name(key)) {
                    invalid = true;
                    break;
                }
                if (current_section.empty()) {
                    invalid = true;
                    break;
                }

                config[current_section][key] = value;
            }
        }
    }

    if (invalid) {
        cout << "ERR " << line_num << '\n';
    }

    return 0;
}
