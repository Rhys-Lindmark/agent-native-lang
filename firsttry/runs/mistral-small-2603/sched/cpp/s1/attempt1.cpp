#include <iostream>
#include <string>
#include <set>
#include <unordered_map>
#include <limits>

struct Task {
    std::string name;
    long long priority;
    size_t index;

    bool operator<(const Task& other) const {
        if (priority != other.priority) {
            return priority > other.priority;
        }
        return index < other.index;
    }
};

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);

    std::set<Task> tasks;
    std::unordered_map<std::string, long long> task_priority;
    std::unordered_map<std::string, size_t> task_index;
    size_t next_index = 0;

    std::string line;
    while (std::getline(std::cin, line)) {
        if (line.empty()) continue;

        size_t first_space = line.find(' ');
        std::string cmd = line.substr(0, first_space);

        if (cmd == "ADD") {
            size_t second_space = line.find(' ', first_space + 1);
            std::string name = line.substr(first_space + 1, second_space - first_space - 1);
            std::string p_str = line.substr(second_space + 1);
            long long p = std::stoll(p_str);

            if (task_priority.find(name) != task_priority.end()) {
                std::cout << "ERR\n";
            } else {
                task_priority[name] = p;
                task_index[name] = next_index;
                tasks.insert({name, p, next_index});
                next_index++;
                std::cout << "OK\n";
            }
        } else if (cmd == "RUN") {
            if (tasks.empty()) {
                std::cout << "IDLE\n";
            } else {
                auto it = tasks.begin();
                std::string name = it->name;
                tasks.erase(it);
                task_priority.erase(name);
                task_index.erase(name);
                std::cout << name << "\n";
            }
        } else if (cmd == "PEEK") {
            if (tasks.empty()) {
                std::cout << "IDLE\n";
            } else {
                std::cout << tasks.begin()->name << "\n";
            }
        } else if (cmd == "BOOST") {
            size_t space_pos = line.find(' ', first_space + 1);
            std::string name = line.substr(first_space + 1, space_pos - first_space - 1);
            std::string d_str = line.substr(space_pos + 1);
            long long d = std::stoll(d_str);

            auto it = task_priority.find(name);
            if (it == task_priority.end()) {
                std::cout << "ERR\n";
            } else {
                long long new_p = it->second + d;
                size_t idx = task_index[name];
                tasks.erase(Task{name, it->second, idx});
                task_priority[name] = new_p;
                tasks.insert({name, new_p, next_index});
                next_index++;
                std::cout << "OK\n";
            }
        } else if (cmd == "COUNT") {
            std::cout << tasks.size() << "\n";
        }
    }

    return 0;
}
