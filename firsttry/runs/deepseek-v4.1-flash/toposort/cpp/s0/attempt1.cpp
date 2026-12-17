#include <iostream>
#include <string>
#include <vector>
#include <map>
#include <set>
#include <sstream>
#include <algorithm>

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);

    std::map<std::string, std::set<std::string>> deps;
    std::set<std::string> allTasks;

    std::string line;
    while (std::getline(std::cin, line)) {
        // Trim whitespace
        size_t start = line.find_first_not_of(" \t\r\n");
        if (start == std::string::npos) continue;
        size_t end = line.find_last_not_of(" \t\r\n");
        line = line.substr(start, end - start + 1);
        if (line.empty()) continue;

        size_t colon = line.find(':');
        if (colon == std::string::npos) {
            // Malformed line; treat whole as task name? Better: skip or treat as name with no deps
            // Task says lines of form name: deps. We'll handle gracefully.
            // Treat as a task with no deps.
            std::istringstream iss(line);
            std::string name;
            if (iss >> name) {
                allTasks.insert(name);
                deps[name]; // ensure entry
            }
            continue;
        }

        std::string namePart = line.substr(0, colon);
        std::string depsPart = line.substr(colon + 1);

        // Trim name
        size_t ns = namePart.find_first_not_of(" \t");
        size_t ne = namePart.find_last_not_of(" \t");
        if (ns == std::string::npos) continue; // empty name, skip
        std::string name = namePart.substr(ns, ne - ns + 1);

        allTasks.insert(name);
        deps[name]; // ensure entry

        std::istringstream iss(depsPart);
        std::string dep;
        while (iss >> dep) {
            allTasks.insert(dep);
            deps[name].insert(dep);
            deps[dep]; // ensure entry for dependency-only tasks
        }
    }

    // Build reverse graph: for each task, list of dependents (tasks that depend on it)
    std::map<std::string, std::set<std::string>> dependents;
    std::map<std::string, int> indegree;
    for (auto& t : allTasks) {
        indegree[t] = 0;
    }
    for (auto& [task, dset] : deps) {
        for (auto& d : dset) {
            dependents[d].insert(task);
            indegree[task]++;
        }
    }

    // Kahn's algorithm with lexicographically smallest ready task
    std::set<std::string> ready;
    for (auto& t : allTasks) {
        if (indegree[t] == 0) ready.insert(t);
    }

    std::vector<std::string> order;
    while (!ready.empty()) {
        std::string cur = *ready.begin();
        ready.erase(ready.begin());
        order.push_back(cur);
        for (auto& dep : dependents[cur]) {
            if (--indegree[dep] == 0) {
                ready.insert(dep);
            }
        }
    }

    if (order.size() != allTasks.size()) {
        std::cout << "CYCLE\n";
    } else {
        for (auto& t : order) {
            std::cout << t << '\n';
        }
    }

    return 0;
}
