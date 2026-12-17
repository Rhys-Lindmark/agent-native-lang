#include <iostream>
#include <string>
#include <unordered_map>
#include <list>

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);

    int C;
    if (!(std::cin >> C)) {
        return 0;
    }

    // For LRU cache: we use a list to maintain order of usage and an unordered_map for O(1) access.
    // The list stores pairs of (key, value). Most recently used is at the front.
    std::list<std::pair<std::string, std::string>> lru_list;
    std::unordered_map<std::string, std::list<std::pair<std::string, std::string>>::iterator> key_to_iter;

    std::string op;
    while (std::cin >> op) {
        if (op == "GET") {
            std::string k;
            std::cin >> k;
            auto it = key_to_iter.find(k);
            if (it != key_to_iter.end()) {
                // Hit: move to front
                lru_list.splice(lru_list.begin(), lru_list, it->second);
                std::cout << it->second->second << "\n";
            } else {
                std::cout << "-1\n";
            }
        } else if (op == "PUT") {
            std::string k, v;
            std::cin >> k >> v;
            
            if (C == 0) {
                // Nothing is ever stored when capacity is 0
                continue;
            }
            
            auto it = key_to_iter.find(k);
            if (it != key_to_iter.end()) {
                // Key exists: update value and move to front
                it->second->second = v;
                lru_list.splice(lru_list.begin(), lru_list, it->second);
            } else {
                // Key doesn't exist: insert new entry at front
                lru_list.push_front({k, v});
                key_to_iter[k] = lru_list.begin();
                
                // Check if we need to evict
                if ((int)lru_list.size() > C) {
                    // Evict least recently used (back of the list)
                    auto last = std::prev(lru_list.end());
                    key_to_iter.erase(last->first);
                    lru_list.pop_back();
                }
            }
        }
    }

    return 0;
}
