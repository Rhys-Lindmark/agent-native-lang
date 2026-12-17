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

    std::map<std::string, std::set<std::string>> adj; 
    std::map<std::string, int> in_degree;
    std::set<std::string> all_nodes;

    std::string line;
    while (std::getline(std::cin, line)) {
        if (line.empty()) continue;
        
        size_t colon_pos = line.find(':');
        if (colon_pos == std::string::npos) continue;

        std::string u_part = line.substr(0, colon_pos);
        std::stringstream ss_u(u_part);
        std::string u;
        if (!(ss_u >> u)) continue;

        all_nodes.insert(u);
        if (in_degree.find(u) == in_degree.end()) in_degree[u] = 0;

        std::string deps_part = line.substr(colon_pos + 1);
        std::stringstream ss_deps(deps_part);
        std::string dep;
        while (ss_deps >> dep) {
            all_nodes.insert(dep);
            if (in_degree.find(dep) == in_degree.end()) in_degree[dep] = 0;
            if (adj[dep].find(u) == adj[dep].end()) {
                adj[dep].insert(u);
                in_degree[u]++;
            }
        }
    }

    if (all_nodes.empty()) return 0;

    std::priority_queue<std::string, std::vector<std::string>, std::greater<std::string>> pq;
    for (const auto& node : all_nodes) {
        if (in_degree[node] == 0) pq.push(node);
    }

    std::vector<std::string> result;
    while (!pq.empty()) {
        std::string curr = pq.top();
        pq.pop();
        result.push_back(curr);
        for (const auto& neighbor : adj[curr]) {
            if (--in_degree[neighbor] == 0) pq.push(neighbor);
        }
    }

    if (result.size() < all_nodes.size()) {
        std::cout << "CYCLE" << std::endl;
    } else {
        for (const auto& task : result) std::cout << task << "\n";
    }
    return 0;
}
