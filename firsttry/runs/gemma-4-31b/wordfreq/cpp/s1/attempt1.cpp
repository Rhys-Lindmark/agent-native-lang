#include <iostream>
#include <string>
#include <vector>
#include <unordered_map>
#include <algorithm>
#include <cctype>

/**
 * Problem: Print the k most frequent words in a text.
 * Constraints: 
 * - Word: maximal run of [a-z0-9] after converting A-Z to lowercase.
 * - Order: Count descending, then word ascending (lexicographical).
 * - k: 0 <= k <= 1000.
 */

struct WordFreq {
    std::string word;
    size_t count;

    // Custom comparator for the requested sorting order
    bool operator<(const WordFreq& other) const {
        if (count != other.count) {
            return count > other.count; // Higher count first
        }
        return word < other.word; // Lexicographical ascending for ties
    }
};

int main() {
    // Optimize I/O
    std::ios_base::sync_with_stdio(false);
    std::cin.tie(NULL);

    int k;
    if (!(std::cin >> k)) {
        return 0;
    }

    // Consume the newline after k to start reading text correctly
    std::string dummy;
    std::getline(std::cin, dummy);

    std::unordered_map<std::string, size_t> freq_map;
    std::string line;
    
    // Read the rest of stdin
    while (std::getline(std::cin, line)) {
        std::string current_word;
        for (unsigned char c : line) {
            if (std::isalnum(c)) {
                // Convert A-Z to lowercase, keep 0-9 as is
                current_word += (char)std::tolower(c);
            } else {
                if (!current_word.empty()) {
                    freq_map[current_word]++;
                    current_word.clear();
                }
            }
        }
        // Handle word ending at the end of the line
        if (!current_word.empty()) {
            freq_map[current_word]++;
            current_word.clear();
        }
    }

    // Convert map to vector for sorting
    std::vector<WordFreq> results;
    results.reserve(freq_map.size());
    for (auto const& [word, count] : freq_map) {
        results.push_back({word, count});
    }

    // Sort based on the defined criteria
    std::sort(results.begin(), results.end());

    // Print up to k results
    int limit = std::min((int)results.size(), k);
    for (int i = 0; i < limit; ++i) {
        std::cout << results[i].word << " " << results[i].count << "\n";
    }

    return 0;
}
