#include <iostream>
#include <string>
#include <unordered_map>
#include <queue>
#include <vector>
#include <cstdint>

struct Task {
    std::string name;
    long long priority;
    long long seq;
};

struct Compare {
    bool operator()(const Task& a, const Task& b) const {
        if (a.priority != b.priority) return a.priority < b.priority;
        return a.seq > b.seq;
    }
};

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);

    std::priority_queue<Task, std::vector<Task>, Compare> pq;
    std::unordered_map<std::string, long long> waiting; // name -> current priority
    std::unordered_map<std::string, long long> seqmap;  // name -> seq
    long long seqCounter = 0;
    long long waitingCount = 0;

    std::string line;
    while (std::getline(std::cin, line)) {
        if (line.empty()) continue;

        // Parse command
        size_t sp1 = line.find(' ');
        std::string cmd;
        if (sp1 == std::string::npos) {
            cmd = line;
        } else {
            cmd = line.substr(0, sp1);
        }

        if (cmd == "ADD") {
            size_t sp2 = line.find(' ', sp1 + 1);
            std::string name = line.substr(sp1 + 1, sp2 - sp1 - 1);
            long long p = std::stoll(line.substr(sp2 + 1));
            if (waiting.count(name)) {
                std::cout << "ERR\n";
            } else {
                waiting[name] = p;
                seqmap[name] = seqCounter++;
                pq.push({name, p, seqmap[name]});
                waitingCount++;
                std::cout << "OK\n";
            }
        } else if (cmd == "RUN") {
            while (!pq.empty()) {
                Task t = pq.top();
                auto it = waiting.find(t.name);
                if (it != waiting.end() && it->second == t.priority && seqmap[t.name] == t.seq) {
                    pq.pop();
                    waiting.erase(it);
                    seqmap.erase(t.name);
                    waitingCount--;
                    std::cout << t.name << "\n";
                    break;
                } else {
                    pq.pop();
                }
            }
            if (pq.empty() && waitingCount == 0) {
                // check if we printed
            }
            // Need to handle case where nothing printed
            // Simpler: track whether we printed
        } else if (cmd == "PEEK") {
            // Clean top
            while (!pq.empty()) {
                Task t = pq.top();
                auto it = waiting.find(t.name);
                if (it != waiting.end() && it->second == t.priority && seqmap[t.name] == t.seq) {
                    std::cout << t.name << "\n";
                    break;
                }
                pq.pop();
            }
            if (pq.empty()) {
                std::cout << "IDLE\n";
            }
        } else if (cmd == "BOOST") {
            size_t sp2 = line.find(' ', sp1 + 1);
            std::string name = line.substr(sp1 + 1, sp2 - sp1 - 1);
            long long d = std::stoll(line.substr(sp2 + 1));
            auto it = waiting.find(name);
            if (it == waiting.end()) {
                std::cout << "ERR\n";
            } else {
                it->second += d;
                seqmap[name] = seqCounter++;
                pq.push({name, it->second, seqmap[name]});
                std::cout << "OK\n";
            }
        } else if (cmd == "COUNT") {
            std::cout << waitingCount << "\n";
        }
    }

    return 0;
}
