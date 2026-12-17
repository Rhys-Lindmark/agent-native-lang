#include <iostream>
#include <string>
#include <vector>
#include <map>
#include <set>
#include <algorithm>
#include <cctype>

using namespace std;

// Trim whitespace (spaces and tabs) from both ends of a string
string trim(const string& s) {
    size_t start = 0;
    while (start < s.size() && (s[start] == ' ' || s[start] == '\t')) {
        start++;
    }
    size_t end = s.size();
    while (end > start && (s[end - 1] == ' ' || s[end - 1] == '\t')) {
        end--;
    }
    return s.substr(start, end - start);
}

// Check if a name is valid: one or more characters from A-Z, a-z, 0-9, _, ., -
bool isValidName(const string& name) {
    if (name.empty()) return false;
    for (char c : name) {
        if (!(isalnum(c) || c == '_' || c == '.' || c == '-')) {
            return false;
        }
    }
    return true;
}

int main() {
    vector<string> lines;
    string line;
    
    // Read all input lines
    while (getline(cin, line)) {
        lines.push_back(line);
    }
    
    int n = lines.size();
    
    // Find the separator "---" if it exists
    int sepIndex = -1;
    for (int i = 0; i < n; i++) {
        if (lines[i] == "---") {
            sepIndex = i;
            break;
        }
    }
    
    // Determine config lines and query lines
    int configEnd = (sepIndex == -1) ? n : sepIndex;
    int queryStart = (sepIndex == -1) ? n : sepIndex + 1;
    
    // Parse config
    map<string, map<string, string>> sections;
    set<string> sectionNames;
    
    bool hasSection = false;
    string currentSection;
    
    for (int i = 0; i < configEnd; i++) {
        const string& rawLine = lines[i];
        string trimmed = trim(rawLine);
        
        // Empty or only whitespace: skip
        if (trimmed.empty()) {
            continue;
        }
        
        // Comment: first char after leading whitespace is ; or #
        if (trimmed[0] == ';' || trimmed[0] == '#') {
            continue;
        }
        
        // Section header: [name]
        if (trimmed[0] == '[' && trimmed.back() == ']') {
            string inner = trimmed.substr(1, trimmed.size() - 2);
            string name = trim(inner);
            
            if (!isValidName(name)) {
                cout << "ERR " << (i + 1) << endl;
                return 0;
            }
            
            currentSection = name;
            sectionNames.insert(name);
            hasSection = true;
            continue;
        }
        
        // Entry: contains =
        size_t eqPos = trimmed.find('=');
        if (eqPos != string::npos) {
            if (!hasSection) {
                cout << "ERR " << (i + 1) << endl;
                return 0;
            }
            
            string keyPart = trimmed.substr(0, eqPos);
            string valPart = trimmed.substr(eqPos + 1);
            
            string key = trim(keyPart);
            string value = trim(valPart);
            
            if (!isValidName(key)) {
                cout << "ERR " << (i + 1) << endl;
                return 0;
            }
            
            // Replace existing value if any
            sections[currentSection][key] = value;
            continue;
        }
        
        // None of the above: invalid line
        cout << "ERR " << (i + 1) << endl;
        return 0;
    }
    
    // Process queries
    for (int i = queryStart; i < n; i++) {
        const string& qline = lines[i];
        if (qline.empty()) continue;
        
        // Parse tokens separated by single space
        vector<string> tokens;
        size_t pos = 0;
        while (pos < qline.size()) {
            size_t nextSpace = qline.find(' ', pos);
            if (nextSpace == string::npos) {
                tokens.push_back(qline.substr(pos));
                break;
            } else {
                tokens.push_back(qline.substr(pos, nextSpace - pos));
                pos = nextSpace + 1;
            }
        }
        
        if (tokens.empty()) continue;
        
        if (tokens[0] == "GET") {
            if (tokens.size() >= 3) {
                string section = tokens[1];
                string key = tokens[2];
                
                auto secIt = sections.find(section);
                if (secIt != sections.end()) {
                    auto keyIt = secIt->second.find(key);
                    if (keyIt != secIt->second.end()) {
                        cout << keyIt->second << "\n";
                    } else {
                        cout << "MISSING\n";
                    }
                } else {
                    cout << "MISSING\n";
                }
            }
        } else if (tokens[0] == "KEYS") {
            if (tokens.size() >= 2) {
                string section = tokens[1];
                
                auto secIt = sections.find(section);
                if (secIt != sections.end()) {
                    if (secIt->second.empty()) {
                        cout << "(none)\n";
                    } else {
                        // Keys are already in a map which sorts them, but we need sorted by byte value
                        // std::map uses less-than comparison on keys, which for strings is lexicographic/byte order
                        vector<string> keys;
                        for (const auto& p : secIt->second) {
                            keys.push_back(p.first);
                        }
                        // Sort by byte value (std::string's default operator< does this)
                        sort(keys.begin(), keys.end());
                        
                        for (size_t j = 0; j < keys.size(); j++) {
                            if (j > 0) cout << " ";
                            cout << keys[j];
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
