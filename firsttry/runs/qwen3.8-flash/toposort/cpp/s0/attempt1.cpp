#include <iostream>
#include <string>
#include <sstream>
#include <vector>
#include <map>
#include <set>
#include <algorithm>
#include <queue>

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);

    // Read all lines from stdin
    std::string line;
    
    // Map: task name -> set of dependencies (tasks it depends on)
    std::map<std::string, std::set<std::string>> deps;
    // Set of all tasks that appear anywhere
    std::set<std::string> allTasks;
    
    while (std::getline(std::cin, line)) {
        // Ignore blank lines
        if (line.empty()) continue;
        
        // Find the colon
        size_t colonPos = line.find(':');
        if (colonPos == std::string::npos) continue; // Malformed line, skip
        
        std::string name = line.substr(0, colonPos);
        // Trim whitespace from name
        size_t start = name.find_first_not_of(" \t\r\n");
        size_t end = name.find_last_not_of(" \t\r\n");
        if (start != std::string::npos && end != std::string::npos) {
            name = name.substr(start, end - start + 1);
        } else {
            name.clear();
        }
        
        if (name.empty()) continue;
        
        allTasks.insert(name);
        
        std::string depPart = line.substr(colonPos + 1);
        std::istringstream iss(depPart);
        std::string dep;
        while (iss >> dep) {
            // Trim any extra whitespace just in case
            if (!dep.empty()) {
                allTasks.insert(dep);
                deps[name].insert(dep);
            }
        }
    }
    
    if (allTasks.empty()) {
        return 0;
    }
    
    // Build adjacency list and in-degree for topological sort with lexicographic tie-breaking
    // For each task u, deps[u] contains tasks that u depends on.
    // So we need edges from dependency -> dependent (i.e., if u depends on v, then v must come before u).
    // In Kahn's algorithm, in-degree of u is the number of its dependencies.
    
    std::map<std::string, int> inDegree;
    std::map<std::string, std::vector<std::string>> adjList; // v -> list of u where u depends on v
    
    for (const auto& task : allTasks) {
        inDegree[task] = 0;
    }
    
    for (const auto& [task, depSet] : deps) {
        for (const auto& dep : depSet) {
            // task depends on dep, so dep -> task edge
            adjList[dep].push_back(task);
            inDegree[task]++;
        }
    }
    
    // Use a min-heap (priority queue with greater comparator) to always pick lexicographically smallest ready task
    // We need a custom comparator or use std::greater
    struct GreaterStr {
        bool operator()(const std::string& a, const std::string& b) const {
            return a > b; // This makes it a min-heap
        }
    };
    
    std::priority_queue<std::string, std::vector<std::string>, GreaterStr> pq;
    
    for (const auto& task : allTasks) {
        if (inDegree[task] == 0) {
            pq.push(task);
        }
    }
    
    std::vector<std::string> result;
    
    while (!pq.empty()) {
        std::string curr = pq.top();
        pq.pop();
        result.push_back(curr);
        
        for (const auto& neighbor : adjList[curr]) {
            inDegree[neighbor]--;
            if (inDegree[neighbor] == 0) {
                pq.push(neighbor);
            }
        }
    }
    
    if (result.size() != allTasks.size()) {
        std::cout << "CYCLE" << std::endl;
    } else {
        for (const auto& task : result) {
            std::cout << task << std::endl;
        }
    }
    
    return 0;
}
