#include <iostream>
#include <string>
#include <vector>
#include <map>
#include <set>
#include <sstream>
#include <algorithm>
#include <cctype>

using namespace std;

static string trim(const string& s) {
    size_t a = 0, b = s.size();
    while (a < b && (s[a] == ' ' || s[a] == '\t')) a++;
    while (b > a && (s[b-1] == ' ' || s[b-1] == '\t')) b--;
    return s.substr(a, b - a);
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

    // section name -> (key -> value) preserving insertion order not needed; use map
    map<string, map<string, string>> sections;
    vector<string> sectionOrder; // not strictly needed
    string currentSection;
    bool inSection = false;
    bool sawSeparator = false;
    long lineNo = 0;

    string line;
    bool error = false;

    while (getline(cin, line)) {
        lineNo++;
        if (!sawSeparator) {
            if (line == "---") {
                sawSeparator = true;
                continue;
            }
            // process config line
            string t = trim(line);
            if (t.empty()) continue;
            if (t[0] == ';' || t[0] == '#') continue;
            if (t.front() == '[') {
                if (t.back() != ']') {
                    cout << "ERR " << lineNo << "\n";
                    error = true;
                    break;
                }
                string name = trim(t.substr(1, t.size() - 2));
                if (!validName(name)) {
                    cout << "ERR " << lineNo << "\n";
                    error = true;
                    break;
                }
                currentSection = name;
                inSection = true;
                if (sections.find(name) == sections.end())
                    sections[name] = map<string, string>();
                continue;
            }
            // entry
            size_t eq = t.find('=');
            if (eq == string::npos) {
                cout << "ERR " << lineNo << "\n";
                error = true;
                break;
            }
            if (!inSection) {
                cout << "ERR " << lineNo << "\n";
                error = true;
                break;
            }
            string key = trim(t.substr(0, eq));
            string val = trim(t.substr(eq + 1));
            if (!validName(key)) {
                cout << "ERR " << lineNo << "\n";
                error = true;
                break;
            }
            sections[currentSection][key] = val;
        } else {
            // query line
            // tokens: GET <section> <key>  OR  KEYS <section>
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
            } else if (cmd == "KEYS") {
                string sec;
                iss >> sec;
                auto it = sections.find(sec);
                if (it == sections.end()) {
                    cout << "MISSING\n";
                } else {
                    if (it->second.empty()) {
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
            }
        }
    }
    (void)error;
    return 0;
}
