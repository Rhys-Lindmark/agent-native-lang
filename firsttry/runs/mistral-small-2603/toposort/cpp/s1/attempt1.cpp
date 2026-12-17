#include <bits/stdc++.h>

using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    unordered_map<string, unordered_set<string>> deps; // task -> set of dependencies
    unordered_set<string> all_tasks;
    string line;

    // Read all tasks and dependencies
    while (getline(cin, line)) {
        if (line.empty()) continue;

        size_t colon_pos = line.find(':');
        if (colon_pos == string::npos) continue; // invalid line format, skip

        string task = line.substr(0, colon_pos);
        all_tasks.insert(task);

        string deps_str = line.substr(colon_pos + 1);
        istringstream iss(deps_str);
        string dep;
        while (iss >> dep) {
            deps[task].insert(dep);
            all_tasks.insert(dep);
        }
    }

    // Build reverse dependency graph (what depends on each task)
    unordered_map<string, unordered_set<string>> reverse_deps;
    for (const auto& [task, task_deps] : deps) {
        for (const string& dep : task_deps) {
            reverse_deps[dep].insert(task);
        }
    }

    // Kahn's algorithm for topological sort
    queue<string> ready;
    unordered_map<string, int> in_degree;

    // Initialize in_degree for all tasks
    for (const string& task : all_tasks) {
        in_degree[task] = 0;
    }

    // Calculate in-degree (number of dependencies for each task)
    for (const auto& [task, task_deps] : deps) {
        for (const string& dep : task_deps) {
            in_degree[task]++;
        }
    }

    // Find tasks with no dependencies
    for (const auto& [task, degree] : in_degree) {
        if (degree == 0) {
            ready.push(task);
        }
    }

    // Use a set to get lexicographical order when multiple tasks are ready
    set<string> ready_set;

    vector<string> result;
    bool has_cycle = false;

    while (!ready.empty() || !ready_set.empty()) {
        // Move from queue to set to maintain lexicographical order
        if (!ready.empty()) {
            string task = ready.front();
            ready.pop();
            ready_set.insert(task);
        }

        if (ready_set.empty()) {
            // This should not happen if we have tasks left but nothing ready
            has_cycle = true;
            break;
        }

        // Get the lexicographically smallest ready task
        auto it = ready_set.begin();
        string current = *it;
        ready_set.erase(it);

        result.push_back(current);

        // Reduce in-degree of tasks that depend on current
        if (reverse_deps.find(current) != reverse_deps.end()) {
            for (const string& dependent : reverse_deps[current]) {
                in_degree[dependent]--;
                if (in_degree[dependent] == 0) {
                    ready.push(dependent);
                }
            }
        }
    }

    // Check if we processed all tasks (if not, there's a cycle)
    if (result.size() != all_tasks.size()) {
        has_cycle = true;
    }

    if (has_cycle) {
        cout << "CYCLE\n";
    } else {
        for (const string& task : result) {
            cout << task << '\n';
        }
    }

    return 0;
}
