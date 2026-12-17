#include <iostream>
#include <string>
#include <unordered_map>
#include <vector>
#include <algorithm>
#include <cctype>

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);

    long long k = 0;
    if (!(std::cin >> k)) {
        // No k available; nothing to do.
        return 0;
    }
    if (k < 0) k = 0;
    if (k > 1000) k = 1000;

    // Consume rest of first line.
    std::string line;
    std::getline(std::cin, line);

    std::unordered_map<std::string, long long> freq;
    freq.reserve(1024);

    std::string word;
    word.reserve(64);

    auto flush = [&]() {
        if (!word.empty()) {
            ++freq[word];
            word.clear();
        }
    };

    char c;
    while (std::cin.get(c)) {
        unsigned char uc = static_cast<unsigned char>(c);
        if (uc >= 'A' && uc <= 'Z') {
            word.push_back(static_cast<char>(uc - 'A' + 'a'));
        } else if ((uc >= 'a' && uc <= 'z') || (uc >= '0' && uc <= '9')) {
            word.push_back(static_cast<char>(uc));
        } else {
            flush();
        }
    }
    flush();

    std::vector<std::pair<std::string, long long>> items;
    items.reserve(freq.size());
    for (auto& kv : freq) {
        items.emplace_back(kv.first, kv.second);
    }

    std::sort(items.begin(), items.end(), [](const auto& a, const auto& b) {
        if (a.second != b.second) return a.second > b.second;
        return a.first < b.first;
    });

    size_t limit = static_cast<size_t>(std::min<long long>(k, static_cast<long long>(items.size())));
    for (size_t i = 0; i < limit; ++i) {
        std::cout << items[i].first << ' ' << items[i].second << '\n';
    }

    return 0;
}
