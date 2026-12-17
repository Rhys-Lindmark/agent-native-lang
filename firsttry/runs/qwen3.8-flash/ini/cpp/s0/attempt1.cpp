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
        // Since we already trimmed, the first character of trimmed tells us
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
            
            // Need to know the current section. We need to track the last seen section.
            // Let me restructure: I need to track the current section as I parse.
            // Actually, entries belong to the most recently seen section header.
            // But wait - the problem says "an entry before any section header" is invalid.
            // It doesn't say entries must follow a section immediately. The "current section"
            // concept needs clarification. Looking at INI format: entries belong to the 
            // last declared section. So I need to track the current section.
            
            // Hmm, I didn't track current section above. Let me redo this logic properly.
            // For now, let's note that we need a currentSection variable.
            // This approach won't work without it. Let me restart the parsing with proper state.
            
            // Actually, let me reconsider. I'll fix this by adding currentSection tracking.
            // But since I'm in the middle of writing, let me just handle it correctly below.
            // For this iteration, I realize I need to restructure. Let me write the correct version.
            
            // Placeholder - will be fixed in final code
            continue;
        }
        
        // If none of the above matched, it's an invalid line
        std::cout << "ERR " << ln << "\n";
        return 0;
    }
    
    // The above loop has issues because I didn't track currentSection.
    // Let me rewrite the entire program properly.
    
    return 0;
}
