#include <iostream>
#include <string>
#include <vector>
#include <map>
#include <set>
#include <sstream>
#include <algorithm>

int main() {
    std::map<std::string, std::set<std::string>> deps;
    std::string line;
    while (std::getline(std::cin, line)) {
        // trim
        size_t start = line.find_first_not_of(" \t\r\n");
        if (start == std::string::npos) continue;
        size_t end = line.find_last_not_of(" \t\r\n");
        std::string trimmed = line.substr(start, end - start + 1);
        
        size_t colon = trimmed.find(':');
        if (colon == std::string::npos) continue;
        std::string name = trimmed.substr(0, colon);
        // trim name
        size_t ns = name.find_first_not_of(" \t");
        size_t ne = name.find_last_not_of(" \t");
        if (ns == std::string::npos) continue;
        name = name.substr(ns, ne - ns + 1);
        
        std::string rest = trimmed.substr(colon + 1);
        std::istringstream iss(rest);
        std::string tok;
        deps[name]; // ensure exists
        while (iss >> tok) {
            deps[name].insert(tok);
            deps[tok]; // ensure dependency task exists
        }
    }
    
    // Kahn's algorithm with lexicographic smallest selection
    std::map<std::string, int> indeg;
    for (auto& [task, ds] : deps) {
        if (!indeg.count(task)) indeg[task] = 0;
    }
    // compute in-degrees properly (count edges)
    std::map<std::string, std::set<std::string>> adj;
    for (auto& [task, ds] : deps) {
        for (auto& d : ds) {
            adj[d].insert(task);
        }
    }
    for (auto& [task, _] : deps) {
        indeg[task] = 0;
    }
    for (auto& [task, ds] : deps) {
        for (auto& d : ds) {
            indeg[task]++;
        }
    }
    
    std::set<std::string> ready;
    for (auto& [task, deg] : indeg) {
        if (deg == 0) ready.insert(task);
    }
    
    std::vector<std::string> order;
    while (!ready.empty()) {
        std::string cur = *ready.begin();
        ready.erase(ready.begin());
        order.push_back(cur);
        if (adj.count(cur)) {
            for (auto& nxt : adj[cur]) {
                indeg[nxt]--;
                if (indeg[nxt] == 0) ready.insert(nxt);
            }
        }
    }
    
    if (order.size() != deps.size()) {
        std::cout << "CYCLE\n";
        return 0;
    }
    
    for (auto& t : order) std::cout << t << "\n";
    return 0;
}
