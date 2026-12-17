#include <iostream>
#include <string>
#include <vector>
#include <unordered_map>
#include <set>

/**
 * The problem requires a priority queue where:
 * 1. We can find the maximum priority.
 * 2. Ties are broken by arrival order (FIFO).
 * 3. We can update the priority of a specific task by name.
 * 4. A BOOSTed task is treated as having arrived "now" (after all others).
 * 
 * To handle this, we use a global sequence counter 'timer'.
 * Each task is represented by {priority, sequence_number, name}.
 * We store these in a std::set to maintain sorting.
 * Since we need to find tasks by name to update them, we use a map.
 */

struct Task {
    long long priority;
    long long sequence;
    std::string name;

    // Sort by priority descending, then by sequence ascending
    bool operator<(const Task& other) const {
        if (priority != other.priority) {
            return priority > other.priority;
        }
        return sequence < other.sequence;
    }
};

int main() {
    // Optimization for fast I/O
    std::ios_base::sync_with_stdio(false);
    std::cin.tie(NULL);

    std::unordered_map<std::string, std::pair<long long, long long>> name_to_data;
    std::set<Task> queue;
    long long timer = 0;

    std::string cmd;
    while (std::cin >> cmd) {
        if (cmd == "ADD") {
            std::string name;
            long long p;
            std::cin >> name >> p;
            if (name_to_data.find(name) != name_to_data.end()) {
                std::cout << "ERR\n";
            } else {
                long long seq = timer++;
                name_to_data[name] = {p, seq};
                queue.insert({p, seq, name});
                std::cout << "OK\n";
            }
        } else if (cmd == "RUN") {
            if (queue.empty()) {
                std::cout << "IDLE\n";
            } else {
                Task top = *queue.begin();
                std::cout << top.name << "\n";
                name_to_data.erase(top.name);
                queue.erase(queue.begin());
            }
        } else if (cmd == "PEEK") {
            if (queue.empty()) {
                std::cout << "IDLE\n";
            } else {
                std::cout << queue.begin()->name << "\n";
            }
        } else if (cmd == "BOOST") {
            std::string name;
            long long d;
            std::cin >> name >> d;
            auto it = name_to_data.find(name);
            if (it == name_to_data.end()) {
                std::cout << "ERR\n";
            } else {
                // Remove old entry from set
                long long old_p = it->second.first;
                long long old_seq = it->second.second;
                queue.erase({old_p, old_seq, name});

                // Update priority and sequence (new arrival time)
                long long new_p = old_p + d;
                long long new_seq = timer++;
                it->second = {new_p, new_seq};
                queue.insert({new_p, new_seq, name});
                std::cout << "OK\n";
            }
        } else if (cmd == "COUNT") {
            std::cout << queue.size() << "\n";
        }
    }

    return 0;
}

