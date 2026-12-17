#include <iostream>
#include <string>
#include <unordered_map>
#include <list>

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);

    long long capacity = 0;
    if (!(std::cin >> capacity)) {
        return 0;
    }
    if (capacity < 0) capacity = 0;

    // LRU list: front = most recently used, back = least recently used
    std::list<std::string> lru;
    struct Entry {
        std::string value;
        std::list<std::string>::iterator it;
    };
    std::unordered_map<std::string, Entry> cache;
    cache.reserve(1024);

    std::string op;
    while (std::cin >> op) {
        if (op == "GET") {
            std::string k;
            if (!(std::cin >> k)) break;
            auto found = cache.find(k);
            if (found == cache.end()) {
                std::cout << "-1\n";
            } else {
                std::cout << found->second.value << '\n';
                lru.splice(lru.begin(), lru, found->second.it);
                found->second.it = lru.begin();
            }
        } else if (op == "PUT") {
            std::string k, v;
            if (!(std::cin >> k >> v)) break;
            if (capacity == 0) {
                continue;
            }
            auto found = cache.find(k);
            if (found != cache.end()) {
                found->second.value = v;
                lru.splice(lru.begin(), lru, found->second.it);
                found->second.it = lru.begin();
            } else {
                if ((long long)cache.size() >= capacity) {
                    const std::string &victim = lru.back();
                    cache.erase(victim);
                    lru.pop_back();
                }
                lru.push_front(k);
                cache.emplace(k, Entry{v, lru.begin()});
            }
        } else {
            std::cout << "ERR\n";
        }
    }

    return 0;
}
