#include <iostream>
#include <unordered_map>
#include <list>
#include <string>

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);

    int C;
    if (!(std::cin >> C)) return 0;

    // LRU cache: list of (key, value), front = most recently used, back = least recently used
    std::list<std::pair<std::string, std::string>> lruList;
    // Map from key to iterator in the list for O(1) access
    std::unordered_map<std::string, std::list<std::pair<std::string, std::string>>::iterator> cacheMap;

    std::string op;
    while (std::cin >> op) {
        if (op == "GET") {
            std::string k;
            std::cin >> k;
            auto it = cacheMap.find(k);
            if (it != cacheMap.end()) {
                // Hit: print value and move to front (most recently used)
                std::cout << it->second->second << '\n';
                // Move to front of list
                lruList.splice(lruList.begin(), lruList, it->second);
                // Update map with new iterator position (after splice, the iterator remains valid but points to moved element)
                // Actually, splice does not invalidate iterators, so it->second is still valid.
                // But we need to make sure cacheMap[k] points to the correct position after splice.
                // Since splice moves the node within the same list, the iterator remains valid and now points to the front.
                // So no update needed in cacheMap.
            } else {
                std::cout << "-1\n";
            }
        } else if (op == "PUT") {
            std::string k, v;
            std::cin >> k >> v;

            if (C == 0) {
                // Nothing is ever stored
                continue;
            }

            auto it = cacheMap.find(k);
            if (it != cacheMap.end()) {
                // Key exists: update value and move to front
                it->second->second = v;
                lruList.splice(lruList.begin(), lruList, it->second);
            } else {
                // New key
                // If at capacity, evict LRU (back of list)
                if ((int)lruList.size() >= C) {
                    auto lastIt = std::prev(lruList.end());
                    std::string oldKey = lastIt->first;
                    cacheMap.erase(oldKey);
                    lruList.pop_back();
                }
                // Insert new entry at front
                lruList.emplace_front(k, v);
                cacheMap[k] = lruList.begin();
            }
        }
    }

    return 0;
}
