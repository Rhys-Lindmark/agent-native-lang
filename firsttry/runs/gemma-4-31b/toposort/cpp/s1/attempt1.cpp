#include <iostream>
#include <string>
#include <sstream>
#include <vector>
#include <map>
#include <set>
#include <queue>
#include <algorithm>

int main() {
    std::ios_base::sync_with_stdio(false);
    std::cin.tie(NULL);

    std::map<std::string, std::set<std::string>> adj; // node -> list of nodes that depend on it
    std::map<std::string, int> in_degree;
    std::set<std::string> all_nodes;

    std::string line;
    while (std::getline(std::cin, line)) {
        if (line.empty()) continue;
        
        std::stringstream ss(line);
        std::string task_with_colon;
        if (!(ss >> task_with_colon)) continue;

        // Remove the colon from the end of the name
        std::string u = task_with_colon;
        if (!u.empty() && u.back() == ':') {
            u.pop_back();
        } else {
            // This case handles if there's a space between name and colon, 
            // though the spec says "name: dep1"
            continue; 
        }

        all_nodes.insert(u);
        if (in_degree.find(u) == in_degree.end()) in_degree[u] = 0;

        std::string dep;
        while (ss >> dep) {
            all_nodes.insert(dep);
            if (in_degree.find(dep) == in_degree.end()) in_degree[dep] = 0;
            
            // If this dependency is new for this task
            if (adj[dep].find(u) == adj[dep].end()) {
                adj[dep].insert(u);
                in_degree[u]++;
            }
        }
    }

    if (all_nodes.empty()) return 0;

    // Lexicographical priority queue (min-heap)
    std::priority_queue<std::string, std::vector<std::string>, std::greater<std::string>> pq;

    for (const auto& node : all_nodes) {
        if (in_degree[node] == 0) {
            pq.push(node);
        }
    }

    std::vector<std::string> result;
    while (!pq.empty()) {
        std::string curr = pq.top();
        pq.pop();
        result.push_back(curr);

        for (const auto& neighbor : adj[curr]) {
            in_degree[neighbor]--;
            if (in_degree[neighbor] == 0) {
                pq.push(neighbor);
            }
        }
    }

    if (result.size() < all_nodes.size()) {
        std::cout << "CYCLE" << std::endl;
    } else {
        for (const auto& task : result) {
            std::cout << task << "\n";
        }
    }

    return 0;
}

