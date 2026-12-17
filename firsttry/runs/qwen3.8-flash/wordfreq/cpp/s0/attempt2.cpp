#include <iostream>
#include <string>
#include <map>
#include <vector>
#include <algorithm>
#include <limits>

int main() {
    int k;
    if (!(std::cin >> k)) {
        std::cout << "ERR\n";
        return 0;
    }
    
    // Consume the rest of the first line (including newline)
    std::cin.ignore(std::numeric_limits<std::streamsize>::max(), '\n');
    
    std::map<std::string, int> freq;
    std::string word;
    char ch;
    
    while (std::cin.get(ch)) {
        // Convert uppercase to lowercase for ASCII letters
        if (ch >= 'A' && ch <= 'Z') {
            ch = ch - 'A' + 'a';
        }
        
        // Check if character is part of a word [a-z0-9]
        if ((ch >= 'a' && ch <= 'z') || (ch >= '0' && ch <= '9')) {
            word += ch;
        } else {
            // Separator: process the current word if non-empty
            if (!word.empty()) {
                freq[word]++;
                word.clear();
            }
        }
    }
    
    // Process any remaining word at EOF
    if (!word.empty()) {
        freq[word]++;
    }
    
    // Build vector of pairs for sorting
    std::vector<std::pair<std::string, int>> items;
    for (const auto& p : freq) {
        items.push_back(p);
    }
    
    // Sort by count descending, then by word ascending (byte order)
    std::sort(items.begin(), items.end(), [](const auto& a, const auto& b) {
        if (a.second != b.second) {
            return a.second > b.second;
        }
        return a.first < b.first;
    });
    
    // Output up to k lines
    int n = std::min(k, static_cast<int>(items.size()));
    for (int i = 0; i < n; ++i) {
        std::cout << items[i].first << " " << items[i].second << "\n";
    }
    
    return 0;
}
