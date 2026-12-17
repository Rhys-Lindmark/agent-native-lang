#include <iostream>
#include <string>
#include <vector>
#include <unordered_map>
#include <queue>

/**
 * The problem requires a priority queue that supports:
 * 1. Addition of tasks.
 * 2. Extraction of the highest priority task.
 * 3. Tie-breaking based on "eligibility" (insertion/boost order).
 * 4. Updating the priority of a specific task (BOOST), which also updates its tie-break order.
 * 
 * Since we need to update priorities and the priority queue doesn't natively support 
 * updating arbitrary elements, we use "lazy deletion". We keep track of the 
 * current priority and a unique sequence number (version) for each task.
 * If a task is boosted, we push a new entry into the priority queue. When popping,
 * we check if the entry's version matches the current version in our map.
 */

struct Task {
    std::string name;
    long long priority;
    long long sequence;

    // Max-heap: Higher priority first. 
    // For equal priority, the one with the smaller sequence (earlier) wins.
    bool operator<(const Task& other) const {
        if (priority != other.priority) {
            return priority < other.priority;
        }
        return sequence > other.sequence; 
    }
};

int main() {
    // Optimize I/O
    std::ios_base::sync_with_stdio(false);
    std::cin.tie(NULL);

    std::string cmd;
    long long global_seq = 0;
    
    // Maps name -> {current_priority, current_sequence}
    std::unordered_map<std::string, std::pair<long long, long long>> active_tasks;
    std::priority_queue<Task> pq;

    while (std::cin >> cmd) {
        if (cmd == "ADD") {
            std::string name;
            long long p;
            std::cin >> name >> p;
            if (active_tasks.find(name) != active_tasks.end()) {
                std::cout << "ERR\n";
            } else {
                long long seq = global_seq++;
                active_tasks[name] = {p, seq};
                pq.push({name, p, seq});
                std::cout << "OK\n";
            }
        } else if (cmd == "RUN") {
            bool found = false;
            while (!pq.empty()) {
                Task top = pq.top();
                pq.pop();
                
                // Check if this entry is still valid (not superseded by a BOOST)
                auto it = active_tasks.find(top.name);
                if (it != active_tasks.end() && it->second.second == top.sequence) {
                    std::cout << top.name << "\n";
                    active_tasks.erase(it);
                    found = true;
                    break;
                }
            }
            if (!found) {
                std::cout << "IDLE\n";
            }
        } else if (cmd == "PEEK") {
            bool found = false;
            while (!pq.empty()) {
                Task top = pq.top();
                auto it = active_tasks.find(top.name);
                if (it != active_tasks.end() && it->second.second == top.sequence) {
                    std::cout << top.name << "\n";
                    found = true;
                    break;
                } else {
                    pq.pop(); // Clean up stale entries
                }
            }
            if (!found) {
                std::cout << "IDLE\n";
            }
        } else if (cmd == "BOOST") {
            std::string name;
            long long d;
            std::cin >> name >> d;
            auto it = active_tasks.find(name);
            if (it == active_tasks.end()) {
                std::cout << "ERR\n";
            } else {
                it->second.first += d;
                it->second.second = global_seq++;
                pq.push({name, it->second.first, it->second.second});
                std::cout << "OK\n";
            }
        } else if (cmd == "COUNT") {
            std::cout << active_tasks.size() << "\n";
        }
    }

    return 0;
}

