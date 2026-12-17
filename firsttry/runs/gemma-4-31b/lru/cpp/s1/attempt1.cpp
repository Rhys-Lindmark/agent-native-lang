#include <iostream>
#include <string>
#include <list>
#include <unordered_map>

/**
 * LRU Cache Implementation using a doubly linked list and a hash map.
 * The list stores the keys in order of use (most recent at the front).
 * The map stores the key and an iterator to its position in the list, along with the value.
 */
class LRUCache {
    size_t capacity;
    std::list<std::string> order;
    std::unordered_map<std::string, std::pair<std::string, std::list<std::string>::iterator>> cache;

public:
    explicit LRUCache(size_t cap) : capacity(cap) {}

    void put(const std::string& key, const std::string& value) {
        if (capacity == 0) return;

        auto it = cache.find(key);
        if (it != cache.end()) {
            // Update existing key: move to front and update value
            order.erase(it->second.second);
            order.push_front(key);
            it->second = {value, order.begin()};
        } else {
            // Add new key
            if (cache.size() >= capacity) {
                // Evict least recently used (back of the list)
                std::string lru = order.back();
                cache.erase(lru);
                order.pop_back();
            }
            order.push_front(key);
            cache[key] = {value, order.begin()};
        }
    }

    std::string get(const std::string& key) {
        if (capacity == 0) return "-1";

        auto it = cache.find(key);
        if (it == cache.end()) {
            return "-1";
        }

        // Move the accessed key to the front (most recently used)
        order.erase(it->second.second);
        order.push_front(key);
        it->second.second = order.begin();

        return it->second.first;
    }
};

int main() {
    // Optimize I/O performance
    std::ios_base::sync_with_stdio(false);
    std::cin.tie(NULL);

    std::string line;
    if (!(std::cin >> line)) return 0;

    size_t capacity = std::stoul(line);
    LRUCache lru(capacity);

    std::string cmd;
    while (std::cin >> cmd) {
        if (cmd == "PUT") {
            std::string k, v;
            if (std::cin >> k >> v) {
                lru.put(k, v);
            }
        } else if (cmd == "GET") {
            std::string k;
            if (std::cin >> k) {
                std::cout << lru.get(k) << "\n";
            }
        }
    }

    return 0;
}

