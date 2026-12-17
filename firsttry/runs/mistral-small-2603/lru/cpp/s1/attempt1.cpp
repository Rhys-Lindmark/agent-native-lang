#include <iostream>
#include <unordered_map>
#include <list>
#include <string>
#include <algorithm>

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);

    int capacity;
    if (!(std::cin >> capacity)) {
        return 0; // No input
    }

    std::unordered_map<std::string, std::pair<std::string, std::list<std::string>::iterator>> cache;
    std::list<std::string> lru_order;

    std::string command;
    while (std::cin >> command) {
        if (command == "GET") {
            std::string key;
            std::cin >> key;

            auto it = cache.find(key);
            if (it == cache.end()) {
                std::cout << "-1\n";
            } else {
                // Move key to front (most recently used)
                lru_order.erase(it->second.second);
                lru_order.push_front(key);
                it->second.second = lru_order.begin();
                std::cout << it->second.first << '\n';
            }
        } else if (command == "PUT") {
            std::string key, value;
            std::cin >> key >> value;

            if (capacity == 0) {
                continue; // Nothing is stored with C=0
            }

            auto it = cache.find(key);
            if (it != cache.end()) {
                // Update existing key
                lru_order.erase(it->second.second);
                lru_order.push_front(key);
                it->second = {value, lru_order.begin()};
            } else {
                // Insert new key
                if (cache.size() >= static_cast<size_t>(capacity)) {
                    // Evict least recently used
                    std::string lru_key = lru_order.back();
                    cache.erase(lru_key);
                    lru_order.pop_back();
                }
                lru_order.push_front(key);
                cache[key] = {value, lru_order.begin()};
            }
        }
    }

    return 0;
}
