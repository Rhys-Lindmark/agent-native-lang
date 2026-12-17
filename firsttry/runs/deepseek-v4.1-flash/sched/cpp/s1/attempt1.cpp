#include <iostream>
#include <string>
#include <unordered_map>
#include <queue>
#include <vector>
#include <cstdint>

struct Task {
    std::string name;
    int64_t priority;
    uint64_t order; // eligibility order, lower = earlier
    bool operator<(const Task& o) const {
        if (priority != o.priority) return priority < o.priority;
        return order > o.order; // min-heap on order for ties
    }
};

int main() {
    std::ios_base::sync_with_stdio(false);
    std::cin.tie(nullptr);

    std::priority_queue<Task> pq;
    std::unordered_map<std::string, int64_t> waiting; // name -> current priority
    std::unordered_map<std::string, uint64_t> orderOf; // name -> order
    uint64_t nextOrder = 0;

    std::string line;
    while (std::getline(std::cin, line)) {
        if (line.empty()) continue;
        // parse command
        size_t sp = line.find(' ');
        std::string cmd = (sp == std::string::npos) ? line : line.substr(0, sp);

        if (cmd == "ADD") {
            size_t sp2 = line.find(' ', sp + 1);
            std::string name = line.substr(sp + 1, sp2 - sp - 1);
            int64_t p = std::stoll(line.substr(sp2 + 1));
            if (waiting.count(name)) {
                std::cout << "ERR\n";
            } else {
                waiting[name] = p;
                orderOf[name] = nextOrder++;
                pq.push({name, p, orderOf[name]});
                std::cout << "OK\n";
            }
        } else if (cmd == "RUN") {
            // pop stale entries
            while (!pq.empty()) {
                Task t = pq.top();
                auto it = waiting.find(t.name);
                if (it == waiting.end() || it->second != t.priority || orderOf[t.name] != t.order) {
                    pq.pop();
                } else {
                    break;
                }
            }
            if (pq.empty()) {
                std::cout << "IDLE\n";
            } else {
                Task t = pq.top();
                pq.pop();
                waiting.erase(t.name);
                orderOf.erase(t.name);
                std::cout << t.name << "\n";
            }
        } else if (cmd == "PEEK") {
            while (!pq.empty()) {
                Task t = pq.top();
                auto it = waiting.find(t.name);
                if (it == waiting.end() || it->second != t.priority || orderOf[t.name] != t.order) {
                    pq.pop();
                } else {
                    break;
                }
            }
            if (pq.empty()) {
                std::cout << "IDLE\n";
            } else {
                std::cout << pq.top().name << "\n";
            }
        } else if (cmd == "BOOST") {
            size_t sp2 = line.find(' ', sp + 1);
            std::string name = line.substr(sp + 1, sp2 - sp - 1);
            int64_t d = std::stoll(line.substr(sp2 + 1));
            auto it = waiting.find(name);
            if (it == waiting.end()) {
                std::cout << "ERR\n";
            } else {
                it->second += d;
                orderOf[name] = nextOrder++;
                pq.push({name, it->second, orderOf[name]});
                std::cout << "OK\n";
            }
        } else if (cmd == "COUNT") {
            std::cout << waiting.size() << "\n";
        }
    }
    return 0;
}
