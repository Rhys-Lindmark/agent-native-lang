#include <iostream>
#include <vector>
#include <unordered_map>
#include <unordered_set>
#include <string>
#include <algorithm>
#include <queue>

using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    unordered_map<string, unordered_set<string>> graph;
    unordered_set<string> all_nodes;

    string line;
    while (getline(cin, line)) {
        if (line.empty()) continue;

        size_t colon_pos = line.find(':');
        if (colon_pos == string::npos) continue;

        string name = line.substr(0, colon_pos);
        string deps_str = line.substr(colon_pos + 1);

        all_nodes.insert(name);

        string dep;
        for (char c : deps_str) {
            if (c == ' ' || c == '\t') {
                if (!dep.empty()) {
                    graph[name].insert(dep);
                    all_nodes.insert(dep);
                    dep.clear();
                }
            } else {
                dep += c;
            }
        }
        if (!dep.empty()) {
            graph[name].insert(dep);
            all_nodes.insert(dep);
        }
    }

    unordered_map<string, int> in_degree;
    for (const auto& [node, _] : graph) {
        in_degree[node] = 0;
    }

    for (const auto& [node, deps] : graph) {
        for (const string& dep : deps) {
            in_degree[dep]++;
        }
    }

    priority_queue<string, vector<string>, greater<string>> ready;
    for (const string& node : all_nodes) {
        if (in_degree[node] == 0) {
            ready.push(node);
        }
    }

    vector<string> topo_order;
    while (!ready.empty()) {
        string current = ready.top();
        ready.pop();
        topo_order.push_back(current);

        if (graph.find(current) != graph.end()) {
            for (const string& neighbor : graph[current]) {
                if (--in_degree[neighbor] == 0) {
                    ready.push(neighbor);
                }
            }
        }
    }

    if (topo_order.size() != all_nodes.size()) {
        cout << "CYCLE\n";
    } else {
        for (const string& task : topo_order) {
            cout << task << '\n';
        }
    }

    return 0;
}
