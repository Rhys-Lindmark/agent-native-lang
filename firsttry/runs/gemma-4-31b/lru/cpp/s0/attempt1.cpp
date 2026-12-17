#include <iostream>
#include <string>
#include <list>
#include <unordered_map>

/**
 * LRU Cache Implementation
 * 
 * We use a doubly linked list (std::list) to maintain the order of access.
 * The front of the list represents the Most Recently Used (MRU) element,
 * and the back represents the Least Recently Used (LRU) element.
 * 
 * A hash map (std::unordered_map) stores the key and an iterator to the 
 * corresponding node in the list for O(1) access and movement.
 */

int main() {
    // Optimize I/O performance
    std::ios_base::sync_with_stdio(false);
    std::cin.tie(NULL);

    int capacity;
    if (!(std::cin >> capacity)) return 0;

    // List stores the keys in order of use: front is MRU, back is LRU
    std::list<std::string> usage_order;
    // Map stores the key and a pair containing the value and its position in the list
    std::unordered_map<std::string, std::pair<std::string, std::list<std::string>::iterator>> cache;

    std::string cmd;
    while (std::cin >> cmd) {
        if (cmd == "PUT") {
            std::string k, v;
            if (!(std::cin >> k >> v)) break;

            if (capacity <= 0) continue;

            auto it = cache.find(k);
            if (it != cache.end()) {
                // Key exists: update value and move to front (MRU)
                it->second.first = v;
                usage_order.erase(it->second.second);
                usage_order.push_front(k);
                it->second.second = usage_order.begin();
            } else {
                // Key doesn't exist: check capacity
                if (cache.size() >= (size_t)capacity) {
                    // Evict the least recently used (back of the list)
                    std::string lru_key = usage_order.back();
                    cache.erase(lru_key);
                    usage_order.pop_back();
                }
                // Insert new element
                usage_order.push_front(k);
                cache[k] = {v, usage_order.begin()};
            }
        } else if (cmd == "GET") {
            std::string k;
            if (!(std::cin >> k)) break;

            auto it = cache.find(k);
            if (it == cache.end()) {
                std::cout << "-1\n";
            } else {
                // Hit: print value and move key to front (MRU)
                std::cout << it->second.first << "\n";
                usage_order.erase(it->second.second);
                usage_order.push_front(k);
                it->second.second = usage_order.begin();
            }
        }
    }

    return 0;
}
