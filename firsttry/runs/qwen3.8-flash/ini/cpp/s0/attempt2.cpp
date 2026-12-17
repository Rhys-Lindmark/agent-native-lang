#include <iostream>
#include <string>
#include <vector>
#include <map>
#include <set>
#include <algorithm>
#include <cctype>

static std::string trim(const std::string& s) {
    size_t start = 0;
    while (start < s.size() && (s[start] == ' ' || s[start] == '\t')) {
        ++start;
    }
    size_t end = s.size();
    while (end > start && (s[end - 1] == ' ' || s[end - 1] == '\t')) {
        --end;
    }
    return s.substr(start, end - start);
}

static bool isValidName(const std::string& name) {
    if (name.empty()) return false;
    for (char c : name) {
        if (!(std::isalnum(static_cast<unsigned char>(c)) || c == '_' || c == '.' || c == '-')) {
            return false;
        }
    }
    return true;
}

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);

    // Data structure: map from section name to map of key->value
    std::map<std::string, std::map<std::string, std::string>> config;
    
    // Track which sections have been defined (for "entry before any section header" check)
    bool seenAnySection = false;
    std::string currentSection;
    
    std::vector<std::string> allLines;
    std::string line;
    int lineNumber = 0;
    bool foundSeparator = false;
    int separatorLineNum = -1;
    
    // Read all lines first
    while (std::getline(std::cin, line)) {
        ++lineNumber;
        allLines.push_back(line);
        if (!foundSeparator && line == "---") {
            foundSeparator = true;
            separatorLineNum = lineNumber;
        }
    }
    
    // Process config lines
    int currentConfigEnd = foundSeparator ? separatorLineNum - 1 : static_cast<int>(allLines.size());
    
    for (int i = 0; i < currentConfigEnd; ++i) {
        const std::string& rawLine = allLines[i];
        int ln = i + 1; // 1-based
        
        std::string trimmed = trim(rawLine);
        
        // Skip empty or whitespace-only lines
        if (trimmed.empty()) {
            continue;
        }
        
        // Check for comment: after leading whitespace, first char is ; or #
        if (trimmed[0] == ';' || trimmed[0] == '#') {
            continue;
        }
        
        // Check for section header: [name]
        if (trimmed.size() >= 2 && trimmed.front() == '[' && trimmed.back() == ']') {
            std::string inner = trimmed.substr(1, trimmed.size() - 2);
            std::string sectionName = trim(inner);
            
            if (!isValidName(sectionName)) {
                std::cout << "ERR " << ln << "\n";
                return 0;
            }
            
            // Section headers can repeat; just ensure the section exists in our map
            if (config.find(sectionName) == config.end()) {
                config[sectionName] = {};
            }
            currentSection = sectionName;
            seenAnySection = true;
            continue;
        }
        
        // Check for entry: contains '='
        size_t eqPos = trimmed.find('=');
        if (eqPos != std::string::npos) {
            std::string keyPart = trimmed.substr(0, eqPos);
            std::string valuePart = trimmed.substr(eqPos + 1);
            
            std::string key = trim(keyPart);
            std::string value = trim(valuePart);
            
            if (!isValidName(key)) {
                std::cout << "ERR " << ln << "\n";
                return 0;
            }
            
            if (!seenAnySection) {
                std::cout << "ERR " << ln << "\n";
                return 0;
            }
            
            // Store the key-value pair in the current section
            config[currentSection][key] = value;
            continue;
        }
        
        // If none of the above matched, it's an invalid line
        std::cout << "ERR " << ln << "\n";
        return 0;
    }
    
    // Process query lines if there was a separator
    if (foundSeparator) {
        for (int i = separatorLineNum; i < static_cast<int>(allLines.size()); ++i) {
            const std::string& qLine = allLines[i];
            std::string trimmedQ = trim(qLine);
            
            if (trimmedQ.empty()) {
                continue;
            }
            
            // Parse query type
            if (trimmedQ.size() >= 4 && trimmedQ.substr(0, 4) == "GET ") {
                std::string rest = trimmedQ.substr(4);
                // Find first space separating section and key
                size_t sp = rest.find(' ');
                if (sp == std::string::npos) {
                    // Malformed query? Problem says queries are well-formed.
                    continue;
                }
                std::string sec = rest.substr(0, sp);
                std::string key = rest.substr(sp + 1);
                
                auto itSec = config.find(sec);
                if (itSec == config.end()) {
                    std::cout << "MISSING\n";
                } else {
                    auto& keysMap = itSec->second;
                    auto itKey = keysMap.find(key);
                    if (itKey == keysMap.end()) {
                        std::cout << "MISSING\n";
                    } else {
                        std::cout << itKey->second << "\n";
                    }
                }
            } else if (trimmedQ.size() >= 5 && trimmedQ.substr(0, 5) == "KEYS ") {
                std::string sec = trimmedQ.substr(5);
                
                auto itSec = config.find(sec);
                if (itSec == config.end()) {
                    std::cout << "MISSING\n";
                } else {
                    auto& keysMap = itSec->second;
                    if (keysMap.empty()) {
                        std::cout << "(none)\n";
                    } else {
                        // Keys are already sorted by byte value since we use std::map with string keys
                        // std::map orders by operator< which for strings is lexicographical (byte-wise for ASCII)
                        bool first = true;
                        for (auto& kv : keysMap) {
                            if (!first) std::cout << " ";
                            std::cout << kv.first;
                            first = false;
                        }
                        std::cout << "\n";
                    }
                }
            }
        }
    }
    
    return 0;
}
