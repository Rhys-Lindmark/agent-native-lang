#include <iostream>
#include <string>
#include <map>
#include <vector>
#include <algorithm>
#include <cctype>

int main() {
    std::ios_base::sync_with_stdio(false);
    std::cin.tie(nullptr);

    int k;
    if (!(std::cin >> k)) {
        // No valid k, but we still exit with 0 per instructions
        return 0;
    }

    // Consume the rest of the first line (the newline after k)
    std::string line;
    std::getline(std::cin, line); // consume remainder of first line

    std::map<std::string, int> freq;

    while (std::getline(std::cin, line)) {
        std::string word;
        for (char c : line) {
            if (c >= 'a' && c <= 'z') {
                word += c;
            } else if (c >= 'A' && c <= 'Z') {
                word += (c - 'A' + 'a');
            } else if (c >= '0' && c <= '9') {
                word += c;
            } else {
                // separator
                if (!word.empty()) {
                    freq[word]++;
                    word.clear();
                }
            }
        }
        // Don't forget the last word on the line
        if (!word.empty()) {
            freq[word]++;
        }
    }

    // Build vector of pairs (word, count)
    std::vector<std::pair<std::string, int>> words;
    words.reserve(freq.size());
    for (const auto& p : freq) {
        words.push_back(p);
    }

    // Sort by count descending, then by word ascending (byte order)
    std::sort(words.begin(), words.end(), [](const std::pair<std::string, int>& a, const std::pair<std::string, int>& b) {
        if (a.second != b.second) {
            return a.second > b.second;
        }
        return a.first < b.first;
    });

    int n = std::min(k, static_cast<int>(words.size()));
    for (int i = 0; i < n; ++i) {
        std::cout << words[i].first << " " << words[i].second << "\n";
    }

    return 0;
}
