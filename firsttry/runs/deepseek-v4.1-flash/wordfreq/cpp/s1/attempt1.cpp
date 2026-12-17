#include <iostream>
#include <string>
#include <vector>
#include <unordered_map>
#include <algorithm>
#include <cctype>

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);

    long long k = 0;
    if (!(std::cin >> k)) {
        std::cout << "ERR\n";
        return 0;
    }
    if (k < 0) k = 0;
    if (k > 1000) k = 1000;

    // consume rest of the first line
    std::string line;
    std::getline(std::cin, line);

    std::unordered_map<std::string, long long> freq;
    std::string cur;

    auto flush = [&]() {
        if (!cur.empty()) {
            ++freq[cur];
            cur.clear();
        }
    };

    char c;
    while (std::cin.get(c)) {
        unsigned char uc = static_cast<unsigned char>(c);
        if (uc >= 'A' && uc <= 'Z') {
            cur.push_back(static_cast<char>(uc - 'A' + 'a'));
        } else if ((uc >= 'a' && uc <= 'z') || (uc >= '0' && uc <= '9')) {
            cur.push_back(static_cast<char>(uc));
        } else {
            flush();
        }
    }
    flush();

    std::vector<std::pair<std::string, long long>> items(freq.begin(), freq.end());
    std::sort(items.begin(), items.end(), [](const auto& a, const auto& b) {
        if (a.second != b.second) return a.second > b.second;
        return a.first < b.first;
    });

    size_t limit = std::min<size_t>(static_cast<size_t>(k), items.size());
    for (size_t i = 0; i < limit; ++i) {
        std::cout << items[i].first << ' ' << items[i].second << '\n';
    }

    return 0;
}
