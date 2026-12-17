#include <iostream>
#include <unordered_map>
#include <list>
#include <string>

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);

    int capacity;
    std::cin >> capacity;
    std::cin.ignore();

    if (capacity < 0 || capacity > 100000) {
        std::cerr << "ERR Invalid capacity\n";
        return 0;
    }

    std::unordered_map<std::string, std::pair<std::string, std::list<std::string>::iterator>> cache;
    std::list<std::string> lru_order;

    std::string line;
    while (std::getline(std::cin, line)) {
        if (line.empty()) continue;

        if (line.find("GET ") == 0) {
            std::string key = line.substr(4);
            auto it = cache.find(key);
            if (it == cache.end()) {
                std::cout << "-1\n";
            } else {
                // Move to front of LRU list
                lru_order.splice(lru_order.begin(), lru_order, it->second.second);
                std::cout << it->second.first << '\n';
            }
        } else if (line.find("PUT ") == 0) {
            if (capacity == 0) continue;

            size_t space_pos = line.find(' ', 4);
            if (space_pos == std::string::npos) continue;

            std::string key = line.substr(4, space_pos - 4);
            std::string value = line.substr(space_pos + 1);

            auto it = cache.find(key);
            if (it != cache.end()) {
                // Update existing entry
                it->second.first = value;
                lru_order.splice(lru_order.begin(), lru_order, it->second.second);
            } else {
                // New entry
                if (cache.size() >= static_cast<size_t>(capacity)) {
                    // Evict least recently used
                    std::string lru_key = lru_order.back();
                    cache.erase(lru_key);
                    lru_order.pop_back();
                }
                lru_order.emplace_front(key);
                cache[key] = {value, lru_order.begin()};
            }
        }
    }

    return 0;
}
