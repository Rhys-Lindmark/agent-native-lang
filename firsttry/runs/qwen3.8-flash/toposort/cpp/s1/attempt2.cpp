#include <iostream>
#include <string>
#include <vector>
#include <map>
#include <set>
#include <sstream>
#include <algorithm>
#include <queue>

using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    // Map from task name to set of dependencies (tasks it depends on)
    map<string, set<string>> deps;
    // Set of all tasks that appear anywhere (as a key or as a dependency)
    set<string> allTasks;

    string line;
    while (getline(cin, line)) {
        // Skip blank lines
        if (line.empty()) continue;
        
        // Find the colon
        size_t colonPos = line.find(':');
        if (colonPos == string::npos) continue; // Invalid line, skip
        
        string taskName = line.substr(0, colonPos);
        // Trim whitespace from task name
        size_t start = taskName.find_first_not_of(" \t");
        size_t end = taskName.find_last_not_of(" \t");
        if (start != string::npos && end != string::npos) {
            taskName = taskName.substr(start, end - start + 1);
        } else {
            continue; // Empty task name after trimming, skip
        }
        
        // Register this task
        allTasks.insert(taskName);
        if (deps.find(taskName) == deps.end()) {
            deps[taskName] = set<string>();
        }
        
        // Parse dependencies
        string depPart = line.substr(colonPos + 1);
        stringstream ss(depPart);
        string dep;
        while (ss >> dep) {
            // Trim any potential whitespace (though >> should handle it)
            if (!dep.empty()) {
                allTasks.insert(dep);
                deps[taskName].insert(dep);
                // Ensure dep is in deps map with empty set if not already present
                if (deps.find(dep) == deps.end()) {
                    deps[dep] = set<string>();
                }
            }
        }
    }

    // If no tasks, print nothing and exit
    if (allTasks.empty()) {
        return 0;
    }

    // Build in-degree map and adjacency list for Kahn's algorithm
    // We need: for each task, how many dependencies it has (in-degree)
    // And for each task, which tasks depend on it (adjacency list)
    
    map<string, int> inDegree;
    map<string, vector<string>> adjList; // u -> v means u must come before v (v depends on u)
    
    // Initialize in-degrees to 0 for all tasks
    for (const auto& t : allTasks) {
        inDegree[t] = 0;
        adjList[t]; // ensure key exists
    }
    
    // For each task, look at its dependencies
    for (const auto& [task, depSet] : deps) {
        for (const auto& d : depSet) {
            // task depends on d, so d -> task edge
            adjList[d].push_back(task);
            inDegree[task]++;
        }
    }
    
    // Use a priority queue (min-heap) to always pick lexicographically smallest ready task
    // Priority queue with greater comparator gives min-heap behavior
    priority_queue<string, vector<string>, greater<string>> pq;
    
    // Push all tasks with in-degree 0
    for (const auto& [task, deg] : inDegree) {
        if (deg == 0) {
            pq.push(task);
        }
    }
    
    vector<string> result;
    int processedCount = 0;
    
    while (!pq.empty()) {
        string curr = pq.top();
        pq.pop();
        result.push_back(curr);
        processedCount++;
        
        // For each task that depends on curr, reduce its in-degree
        for (const auto& next : adjList[curr]) {
            inDegree[next]--;
            if (inDegree[next] == 0) {
                pq.push(next);
            }
        }
    }
    
    // Check for cycle
    if (processedCount != static_cast<int>(allTasks.size())) {
        cout << "CYCLE" << endl;
    } else {
        for (const auto& t : result) {
            cout << t << endl;
        }
    }
    
    return 0;
}
