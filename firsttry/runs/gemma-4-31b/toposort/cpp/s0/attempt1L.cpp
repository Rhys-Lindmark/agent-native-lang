#include <iostream>
#include <string>
#include <vector>
#include <sstream>
#include <map>
#include <set>
#include <queue>
#include <algorithm>

int main() {
    std::ios_base::sync_with_stdio(false);
    std::cin.tie(NULL);

    std::map<std::string, std::set<std::string>> adj; 
    std::map<std::string, int> in_degree;
    std::set<std::string> all_nodes;

    std::string line;
    while (std::getline(std::cin, line)) {
        if (line.empty()) continue;

        std::stringstream ss(line);
        std::string token;
        if (!(ss >> token)) continue;

        // Extract task name (remove trailing colon)
        std::string task = token;
        if (!task.empty() && task.back() == ':') {
            task.pop_back();
        }

        all_nodes.insert(task);
        if (in_degree.find(task) == in_degree.end()) in_degree[task] = 0;

        std::string dep;
        while (ss >> dep) {
            if (dep == ":") continue;
            
            // Only add edge if it doesn't exist to maintain correct in_degree
            if (adj[dep].find(task) == adj[dep].end()) {
                adj[dep].insert(task);
                in_degree[task]++;
                all_nodes.insert(dep);
                if (in_degree.find(dep) == in_degree.end()) in_degree[dep] = 0;
            }
        }
    }

    if (all_nodes.empty()) return 0;

    // Min-priority queue to get lexicographically smallest task
    std::priority_queue<std::string, std::vector<std::string>, std::greater<std::string>> pq;

    for (auto const& [node, degree] : in_degree) {
        if (degree == 0) {
            pq.push(node);
        }
    }

    std::vector<std::string> result;
    while (!pq.empty()) {
        std::string u = pq.top();
        pq.pop();
        result.push_back(u);

        for (const std::string& v : adj[u]) {
            in_degree[v]--;
            if (in_degree[v] == 0) {
                pq.push(v);
            }
        }
    }

    if (result.size() < all_nodes.size()) {
        std::cout << "CYCLE" << std::endl;
    } else {
        for (const std::string& s : result) {
            std::cout << s << "\n";
        }
    }

    return 0;
}

