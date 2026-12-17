#include <iostream>
#include <string>
#include <vector>
#include <map>
#include <set>
#include <cctype>
#include <algorithm>
#include <sstream>

using namespace std;

bool is_valid_name_char(char c) {
    return isalnum(c) || c == '_' || c == '.' || c == '-';
}

bool is_valid_name(const string& name) {
    if (name.empty()) return false;
    for (char c : name) {
        if (!is_valid_name_char(c)) return false;
    }
    return true;
}

bool parse_config(istream& in, map<string, map<string, string>>& config, int& error_line) {
    string line;
    int line_num = 0;
    string current_section;

    while (getline(in, line)) {
        line_num++;

        // Trim leading and trailing whitespace
        size_t start = line.find_first_not_of(" \t");
        if (start == string::npos) {
            // Empty line
            continue;
        }
        size_t end = line.find_last_not_of(" \t");
        string trimmed = line.substr(start, end - start + 1);

        // Check for comment
        if (trimmed[0] == ';' || trimmed[0] == '#') {
            continue;
        }

        // Check for section header
        if (trimmed[0] == '[' && trimmed.back() == ']') {
            string section_name = trimmed.substr(1, trimmed.size() - 2);
            // Trim section name
            size_t sec_start = section_name.find_first_not_of(" \t");
            if (sec_start == string::npos) {
                error_line = line_num;
                return false;
            }
            size_t sec_end = section_name.find_last_not_of(" \t");
            section_name = section_name.substr(sec_start, sec_end - sec_start + 1);

            if (!is_valid_name(section_name)) {
                error_line = line_num;
                return false;
            }

            current_section = section_name;
            continue;
        }

        // Check for entry
        size_t eq_pos = trimmed.find('=');
        if (eq_pos != string::npos) {
            if (current_section.empty()) {
                error_line = line_num;
                return false;
            }

            string key = trimmed.substr(0, eq_pos);
            string value = trimmed.substr(eq_pos + 1);

            // Trim key and value
            size_t key_start = key.find_first_not_of(" \t");
            if (key_start == string::npos) {
                error_line = line_num;
                return false;
            }
            size_t key_end = key.find_last_not_of(" \t");
            key = key.substr(key_start, key_end - key_start + 1);

            size_t val_start = value.find_first_not_of(" \t");
            if (val_start == string::npos) {
                value = "";
            } else {
                size_t val_end = value.find_last_not_of(" \t");
                value = value.substr(val_start, val_end - val_start + 1);
            }

            if (!is_valid_name(key)) {
                error_line = line_num;
                return false;
            }

            config[current_section][key] = value;
            continue;
        }

        // Invalid line
        error_line = line_num;
        return false;
    }

    return true;
}

void process_queries(istream& in, const map<string, map<string, string>>& config) {
    string line;
    bool has_separator = false;

    // Read until we find the separator or EOF
    while (getline(in, line)) {
        if (line == "---") {
            has_separator = true;
            break;
        }
    }

    // If we didn't find a separator, we've already processed all input
    if (!has_separator) {
        return;
    }

    // Process the query lines
    while (getline(in, line)) {
        if (line.empty()) continue;

        istringstream iss(line);
        string cmd;
        iss >> cmd;

        if (cmd == "GET") {
            string section, key;
            if (iss >> section >> key) {
                auto sec_it = config.find(section);
                if (sec_it == config.end()) {
                    cout << "MISSING\n";
                } else {
                    auto key_it = sec_it->second.find(key);
                    if (key_it == sec_it->second.end()) {
                        cout << "MISSING\n";
                    } else {
                        cout << key_it->second << "\n";
                    }
                }
            }
        } else if (cmd == "KEYS") {
            string section;
            if (iss >> section) {
                auto sec_it = config.find(section);
                if (sec_it == config.end()) {
                    cout << "MISSING\n";
                } else {
                    const auto& keys = sec_it->second;
                    if (keys.empty()) {
                        cout << "(none)\n";
                    } else {
                        vector<string> sorted_keys;
                        for (const auto& kv : keys) {
                            sorted_keys.push_back(kv.first);
                        }
                        sort(sorted_keys.begin(), sorted_keys.end());
                        for (size_t i = 0; i < sorted_keys.size(); i++) {
                            if (i > 0) cout << " ";
                            cout << sorted_keys[i];
                        }
                        cout << "\n";
                    }
                }
            }
        }
    }
}

int main() {
    map<string, map<string, string>> config;
    int error_line = -1;

    if (!parse_config(cin, config, error_line)) {
        cout << "ERR " << error_line << "\n";
        return 0;
    }

    process_queries(cin, config);
    return 0;
}
