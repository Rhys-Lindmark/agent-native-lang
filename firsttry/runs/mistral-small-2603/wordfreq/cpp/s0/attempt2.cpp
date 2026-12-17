#include <iostream>
#include <string>
#include <vector>
#include <unordered_map>
#include <algorithm>
#include <cctype>
#include <limits>

using namespace std;

struct WordCount {
    string word;
    size_t count;

    bool operator<(const WordCount& other) const {
        if (count != other.count) {
            return count > other.count;
        }
        return word < other.word;
    }
};

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int k;
    if (!(cin >> k)) {
        // If we can't read k, output ERR and exit
        cout << "ERR\n";
        return 0;
    }
    cin.ignore(numeric_limits<streamsize>::max(), '\n');

    unordered_map<string, size_t> word_counts;
    string word;

    while (cin >> word) {
        // Process the word: convert to lowercase and keep only [a-z0-9]
        string processed;
        for (char c : word) {
            if (isalnum(c)) {
                processed += tolower(c);
            }
        }

        if (!processed.empty()) {
            word_counts[processed]++;
        }
    }

    vector<WordCount> word_counts_vec;
    for (const auto& pair : word_counts) {
        word_counts_vec.push_back({pair.first, pair.second});
    }

    sort(word_counts_vec.begin(), word_counts_vec.end());

    size_t output_count = min(static_cast<size_t>(k), word_counts_vec.size());
    for (size_t i = 0; i < output_count; ++i) {
        cout << word_counts_vec[i].word << " " << word_counts_vec[i].count << "\n";
    }

    return 0;
}
