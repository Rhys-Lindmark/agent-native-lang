#include <iostream>
#include <string>
#include <unordered_map>
#include <vector>
#include <algorithm>
#include <cctype>

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);

    int k;
    if (!(std::cin >> k)) {
        // If we can't read k, output nothing and exit
        return 0;
    }
    std::cin.ignore(); // Skip the newline after k

    std::unordered_map<std::string, int> word_counts;
    std::string word;

    // Read the rest of stdin
    while (std::getline(std::cin, word)) {
        std::string current_word;
        for (char c : word) {
            if (std::isalnum(static_cast<unsigned char>(c))) {
                current_word += std::tolower(static_cast<unsigned char>(c));
            } else {
                if (!current_word.empty()) {
                    word_counts[current_word]++;
                    current_word.clear();
                }
            }
        }
        if (!current_word.empty()) {
            word_counts[current_word]++;
        }
    }

    // Convert to vector for sorting
    std::vector<std::pair<std::string, int>> sorted_words(word_counts.begin(), word_counts.end());

    // Sort by descending count, then ascending word
    std::sort(sorted_words.begin(), sorted_words.end(),
        [](const auto& a, const auto& b) {
            if (a.second != b.second) {
                return a.second > b.second;
            }
            return a.first < b.first;
        });

    // Output up to k words
    int count = 0;
    for (const auto& [w, cnt] : sorted_words) {
        if (count++ >= k) break;
        std::cout << w << ' ' << cnt << '\n';
    }

    return 0;
}
