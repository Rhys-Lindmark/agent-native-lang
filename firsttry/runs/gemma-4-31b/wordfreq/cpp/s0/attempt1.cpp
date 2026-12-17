#include <iostream>
#include <string>
#include <vector>
#include <unordered_map>
#include <algorithm>
#include <cctype>

/**
 * Problem: Print the k most frequent words in a text.
 * A word is a maximal run of [a-z0-9] after converting A-Z to lowercase.
 * Sorting: count descending, then word ascending (lexicographical).
 */

struct WordFreq {
    std::string word;
    size_t count;

    // Custom comparator for sorting requirements
    bool operator<(const WordFreq& other) const {
        if (count != other.count) {
            return count > other.count; // Descending count
        }
        return word < other.word; // Ascending word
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

    // Use an unordered_map to count occurrences of each word
    std::unordered_map<std::string, size_t> freq_map;
    
    std::string line;
    // Consume the newline after k
    std::getline(std::cin, line);

    // Read the rest of the input
    while (std::getline(std::cin, line)) {
        std::string current_word;
        for (unsigned char c : line) {
            if (std::isalnum(c)) {
                // Convert A-Z to lowercase, keep 0-9 as is
                current_word += static_cast<char>(std::tolower(c));
            } else {
                if (!current_word.empty()) {
                    freq_map[current_word]++;
                    current_word.clear();
                }
            }
        }
        // Handle the last word in the line if it exists
        if (!current_word.empty()) {
            freq_map[current_word]++;
        }
    }

    // Transfer map to a vector for sorting
    std::vector<WordFreq> results;
    results.reserve(freq_map.size());
    for (auto const& [word, count] : freq_map) {
        results.push_back({word, count});
    }

    // Sort based on the specified criteria
    std::sort(results.begin(), results.end());

    // Print up to k results
    int printed = 0;
    for (const auto& wf : results) {
        if (printed >= k) break;
        std::cout << wf.word << " " << wf.count << "\n";
        printed++;
    }

    return 0;
}

