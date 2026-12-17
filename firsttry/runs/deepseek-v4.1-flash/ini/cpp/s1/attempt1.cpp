#include <iostream>
#include <string>
#include <vector>
#include <map>
#include <set>
#include <sstream>
#include <algorithm>

using namespace std;

static string trim(const string& s) {
    size_t a = s.find_first_not_of(" \t");
    if (a == string::npos) return "";
    size_t b = s.find_last_not_of(" \t");
    return s.substr(a, b - a + 1);
}

static bool validName(const string& s) {
    if (s.empty()) return false;
    for (char c : s) {
        if (!((c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z') ||
              (c >= '0' && c <= '9') || c == '_' || c == '.' || c == '-'))
            return false;
    }
    return true;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    map<string, map<string, string>> sections;
    string currentSection;
    bool hasSection = false;
    bool inQueries = false;
    long long lineNo = 0;
    bool error = false;

    string line;
    while (getline(cin, line)) {
        ++lineNo;
        if (inQueries) {
            // query line
            istringstream iss(line);
            string cmd;
            iss >> cmd;
            if (cmd == "GET") {
                string sec, key;
                iss >> sec >> key;
                auto it = sections.find(sec);
                if (it == sections.end()) {
                    cout << "MISSING\n";
                } else {
                    auto kit = it->second.find(key);
                    if (kit == it->second.end()) cout << "MISSING\n";
                    else cout << kit->second << "\n";
                }
            } else { // KEYS
                string sec;
                iss >> sec;
                auto it = sections.find(sec);
                if (it == sections.end()) {
                    cout << "MISSING\n";
                } else if (it->second.empty()) {
                    cout << "(none)\n";
                } else {
                    bool first = true;
                    for (auto& kv : it->second) {
                        if (!first) cout << ' ';
                        cout << kv.first;
                        first = false;
                    }
                    cout << "\n";
                }
            }
            continue;
        }

        // config mode
        string t = trim(line);
        if (t.empty()) continue;
        if (t[0] == ';' || t[0] == '#') continue;
        if (t.front() == '[' && t.back() == ']') {
            string name = trim(t.substr(1, t.size() - 2));
            if (!validName(name)) {
                cout << "ERR " << lineNo << "\n";
                error = true;
                break;
            }
            currentSection = name;
            hasSection = true;
            if (sections.find(name) == sections.end())
                sections[name] = map<string, string>();
            continue;
        }
        // entry or invalid
        // check if line is exactly "---"
        if (line == "---") {
            inQueries = true;
            continue;
        }
        size_t eq = t.find('=');
        if (eq == string::npos) {
            cout << "ERR " << lineNo << "\n";
            error = true;
            break;
        }
        string key = trim(t.substr(0, eq));
        string value = trim(t.substr(eq + 1));
        if (!validName(key) || !hasSection) {
            cout << "ERR " << lineNo << "\n";
            error = true;
            break;
        }
        sections[currentSection][key] = value;
    }

    (void)error;
    return 0;
}
