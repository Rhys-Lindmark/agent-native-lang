#include <iostream>
#include <string>
#include <unordered_map>
#include <list>

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);

    long long C;
    if (!(std::cin >> C)) {
        return 0;
    }

    std::list<std::pair<std::string, std::string>> lru;
    std::unordered_map<std::string, std::list<std::pair<std::string, std::string>>::iterator> cache;

    std::string op;
    while (std::cin >> op) {
        if (op == "GET") {
            std::string k;
            std::cin >> k;
            auto it = cache.find(k);
            if (it == cache.end()) {
                std::cout << "-1\n";
            } else {
                auto listIt = it->second;
                std::cout << listIt->second << "\n";
                lru.splice(lru.begin(), lru, listIt);
            }
        } else if (op == "PUT") {
            std::string k, v;
            std::cin >> k >> v;
            if (C == 0) {
                continue;
            }
            auto it = cache.find(k);
            if (it != cache.end()) {
                auto listIt = it->second;
                listIt->second = v;
                lru.splice(lru.begin(), lru, listIt);
            } else {
                lru.emplace_front(k, v);
                cache[k] = lru.begin();
                if ((long long)cache.size() > C) {
                    auto last = lru.end();
                    --last;
                    cache.erase(last->first);
                    lru.pop_back();
                }
            }
        }
    }

    return 0;
}
