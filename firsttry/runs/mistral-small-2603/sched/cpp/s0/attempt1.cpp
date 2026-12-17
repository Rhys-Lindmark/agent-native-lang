#include <iostream>
#include <string>
#include <map>
#include <set>
#include <vector>
#include <sstream>

struct Task {
    std::string name;
    int priority;
    long long timestamp;
};

struct Compare {
    bool operator()(const Task& a, const Task& b) const {
        if (a.priority != b.priority) return a.priority > b.priority;
        return a.timestamp < b.timestamp;
    }
};

int main() {
    std::ios_base::sync_with_stdio(false);
    std::cin.tie(nullptr);

    std::map<std::string, std::set<Task, Compare>::iterator> task_map;
    std::set<Task, Compare> task_set;
    long long time_counter = 0;

    std::string line;
    while (std::getline(std::cin, line)) {
        if (line.empty()) continue;

        std::istringstream iss(line);
        std::string command;
        iss >> command;

        if (command == "ADD") {
            std::string name;
            int priority;
            iss >> name >> priority;
            if (task_map.find(name) != task_map.end()) {
                std::cout << "ERR\n";
            } else {
                Task t{name, priority, time_counter++};
                auto it = task_set.insert(t).first;
                task_map[name] = it;
                std::cout << "OK\n";
            }
        } else if (command == "RUN") {
            if (task_set.empty()) {
                std::cout << "IDLE\n";
            } else {
                auto it = task_set.begin();
                std::cout << it->name << '\n';
                task_map.erase(it->name);
                task_set.erase(it);
            }
        } else if (command == "PEEK") {
            if (task_set.empty()) {
                std::cout << "IDLE\n";
            } else {
                std::cout << task_set.begin()->name << '\n';
            }
        } else if (command == "BOOST") {
            std::string name;
            int delta;
            iss >> name >> delta;
            auto it_map = task_map.find(name);
            if (it_map == task_map.end()) {
                std::cout << "ERR\n";
            } else {
                auto it_set = it_map->second;
                Task t = *it_set;
                task_set.erase(it_set);
                t.priority += delta;
                t.timestamp = time_counter++;
                auto new_it = task_set.insert(t).first;
                task_map[name] = new_it;
                std::cout << "OK\n";
            }
        } else if (command == "COUNT") {
            std::cout << task_set.size() << '\n';
        }
    }

    return 0;
}
