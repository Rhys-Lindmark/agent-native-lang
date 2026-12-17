#include <iostream>
#include <string>
#include <vector>
#include <sstream>
#include <map>
#include <set>
#include <queue>
#include <algorithm>

/**
 * The problem asks for a topological sort of a dependency graph.
 * To ensure the lexicographically smallest task is picked when multiple 
 * tasks are available, we use a priority queue (min-heap).
 */

int main() {
    // Optimize I/O
    std::ios_base::sync_with_stdio(false);
    std::cin.tie(NULL);

    std::map<std::string, std::set<std::string>> adj; // task -> tasks that depend on it
    std::map<std::string, int> in_degree;
    std::set<std::string> all_nodes;

    std::string line;
    while (std::getline(std::cin, line)) {
        if (line.empty()) continue;

        std::stringstream ss(line);
        std::string target;
        if (!(ss >> target)) continue;
        
        // Remove trailing colon if present (the input format is "name:")
        if (!target.empty() && target.back() == ':') {
            target.pop_back();
        } else {
            // If the colon was separated by space, we need to handle the case 
            // where target is just the name and the next token is the colon.
            // However, the prompt says "name: dep1 dep2", implying name: is one token.
            // To be safe, if the first token doesn't end in ':', 
            // we check if the next token is just ':'.
            std::string next;
            if (ss >> next && next == ":") {
                // Correct, target is already the name.
            } else {
                // This case handles if the colon is missing or formatted differently,
                // but based on "name: dep1", target usually contains the colon.
            }
        }

        all_nodes.insert(target);
        if (in_degree.find(target) == in_degree.end()) in_degree[target] = 0;

        std::string dep;
        while (ss >> dep) {
            // The problem states "name: dep1 dep2". If the first token was "name:",
            // and the line is "name: dep1", dep will be "dep1".
            // If the line is "name : dep1", the first token is "name", second is ":".
            // We must filter out the colon if it appears as a separate token.
            if (dep == ":") continue;

            all_nodes.insert(dep);
            if (in_degree.find(dep) == in_degree.end()) in_degree[dep] = 0;

            // Avoid counting duplicate dependencies for the same task
            // We use a temporary set per target to track seen dependencies in this line
            // But the problem says "union" of dependencies across lines.
            // We need a way to ensure we don't increment in_degree multiple times for the same edge.
        }
    }

    // Re-parsing logic to handle the union of dependencies correctly
    // Let's restart the input processing to be more robust.
}
