#include <iostream>
#include <string>
#include <vector>
#include <sstream>
#include <map>
#include <set>
#include <queue>
#include <algorithm>

int main() {
    // Optimize I/O performance
    std::ios_base::sync_with_stdio(false);
    std::cin.tie(NULL);

    std::map<std::string, std::set<std::string>> adj; // dep -> list of tasks that depend on it
    std::map<std::string, int> in_degree;
    std::set<std::string> all_nodes;

    std::string line;
    while (std::getline(std::cin, line)) {
        if (line.empty()) continue;

        // Find the colon to separate the target task from its dependencies
        size_t colon_pos = line.find(':');
        if (colon_pos == std::string::npos) continue;

        std::string target_part = line.substr(0, colon_pos);
        std::string deps_part = line.substr(colon_pos + 1);

        // Extract the target name (trim whitespace)
        std::stringstream ss_target(target_part);
        std::string target;
        if (!(ss_target >> target)) continue;

        all_nodes.insert(target);
        if (in_degree.find(target) == in_degree.end()) {
            in_degree[target] = 0;
        }

        // Extract dependencies
        std::stringstream ss_deps(deps_part);
        std::string dep;
        while (ss_deps >> dep) {
            all_nodes.insert(dep);
            if (in_degree.find(dep) == in_degree.end()) {
                in_degree[dep] = 0;
            }
            
            // Only add edge and increment in_degree if this dependency is new for this target
            // We check if target is already in the adjacency list of dep
            if (adj[dep].find(target) == adj[dep].end()) {
                adj[dep].insert(target);
                in_degree[target]++;
            }
        }
    }

    if (all_nodes.empty()) return 0;

    // Min-priority queue to ensure lexicographically smallest task is picked first
    std::priority_queue<std::string, std::vector<std::string>, std::greater<std::string>> pq;

    // Initialize PQ with all nodes that have 0 dependencies
    for (const auto& node : all_nodes) {
        if (in_degree[node] == 0) {
            pq.push(node);
        }
    }

    std::vector<std::string> sorted_tasks;
    while (!pq.empty()) {
        std::string u = pq.top();
        pq.pop();
        sorted_tasks.push_back(u);

        if (adj.count(u)) {
            for (const std::string& v : adj[u]) {
                in_degree[v]--;
                if (in_degree[v] == 0) {
                    pq.push(v);
                }
            }
        }
    }

    // If the number of sorted tasks is less than total nodes, a cycle exists
    if (sorted_tasks.size() < all_nodes.size()) {
        std::cout << "CYCLE" << std::endl;
    } else {
        for (const std::string& task : sorted_tasks) {
            std::cout << task << "\n";
        }
    }

    return 0;
}
