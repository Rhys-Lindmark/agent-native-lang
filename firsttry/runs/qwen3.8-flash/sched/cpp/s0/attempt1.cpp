#include <iostream>
#include <string>
#include <queue>
#include <unordered_map>
#include <vector>

using namespace std;

struct Task {
    string name;
    long long priority;
    long long eligible_time; // The time when this task became "eligible" for tie-breaking
    
    bool operator<(const Task& other) const {
        // For max-heap: higher priority comes first
        if (priority != other.priority) {
            return priority < other.priority; // lower priority means it's "less" in heap order, so higher goes to top
        }
        // Among equal priorities, the one that became eligible EARLIER wins
        // So smaller eligible_time should come first
        return eligible_time > other.eligible_time; // later eligible_time is "less", so earlier goes to top
    }
};

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    
    priority_queue<Task> pq;
    unordered_map<string, pair<long long, long long>> waiting_tasks; 
    // map from name -> (priority, eligible_time)
    // We also need to know if a task is currently in the queue and valid.
    // Since we can't remove from priority_queue easily, we use lazy deletion.
    
    // Actually, let's track:
    // - current state of each waiting task: its priority and eligible_time
    // - when we BOOST, we update the task's priority and eligible_time, and push a new entry into PQ.
    // - when we RUN or PEEK, we pop from PQ until we find an entry that matches the current state of the task.
    
    // Let me redesign with lazy deletion approach.
    
    struct Entry {
        string name;
        long long priority;
        long long eligible_time;
        
        bool operator<(const Entry& other) const {
            if (priority != other.priority) {
                return priority < other.priority;
            }
            return eligible_time > other.eligible_time;
        }
    };
    
    priority_queue<Entry> entries;
    unordered_map<string, pair<long long, long long>> task_state; 
    // name -> (current_priority, current_eligible_time)
    // If a task is not in this map, it's not waiting.
    
    long long global_time = 0; // Incremented on ADD and BOOST to determine eligibility order
    
    string line;
    while (getline(cin, line)) {
        if (line.empty()) continue;
        
        // Parse tokens
        vector<string> tokens;
        size_t pos = 0;
        while (pos < line.size()) {
            size_t next_space = line.find(' ', pos);
            if (next_space == string::npos) {
                tokens.push_back(line.substr(pos));
                break;
            } else {
                tokens.push_back(line.substr(pos, next_space - pos));
                pos = next_space + 1;
            }
        }
        
        if (tokens.empty()) continue;
        
        string cmd = tokens[0];
        
        if (cmd == "ADD") {
            if (tokens.size() < 3) continue;
            string name = tokens[1];
            long long p = stoll(tokens[2]);
            
            if (task_state.find(name) != task_state.end()) {
                cout << "ERR\n";
            } else {
                global_time++;
                task_state[name] = {p, global_time};
                entries.push({name, p, global_time});
                cout << "OK\n";
            }
        } else if (cmd == "RUN") {
            // Find the highest priority valid entry
            while (!entries.empty()) {
                Entry top = entries.top();
                auto it = task_state.find(top.name);
                
                // Check if this entry is still valid
                if (it == task_state.end()) {
                    // Task no longer waiting (shouldn't happen if we handle removal correctly, but just in case)
                    entries.pop();
                    continue;
                }
                
                long long cur_prio = it->second.first;
                long long cur_elig = it->second.second;
                
                if (top.priority == cur_prio && top.eligible_time == cur_elig) {
                    // Valid entry
                    entries.pop();
                    task_state.erase(it);
                    cout << top.name << "\n";
                    break;
                } else {
                    // Stale entry, discard
                    entries.pop();
                }
            }
            
            if (entries.empty() || /* loop exited without finding valid */ false) {
                // Need to check if we actually found something
                // Let me restructure
            }
            
            // Better approach: check after the while loop whether we printed something
            // Let me rewrite RUN logic more carefully
        } else if (cmd == "PEEK") {
            // Similar to RUN but don't remove
            while (!entries.empty()) {
                Entry top = entries.top();
                auto it = task_state.find(top.name);
                
                if (it == task_state.end()) {
                    entries.pop();
                    continue;
                }
                
                long long cur_prio = it->second.first;
                long long cur_elig = it->second.second;
                
                if (top.priority == cur_prio && top.eligible_time == cur_elig) {
                    cout << top.name << "\n";
                    break;
                } else {
                    entries.pop();
                }
            }
            
            if (entries.empty()) {
                cout << "IDLE\n";
            }
        } else if (cmd == "BOOST") {
            if (tokens.size() < 3) continue;
            string name = tokens[1];
            long long d = stoll(tokens[2]);
            
            auto it = task_state.find(name);
            if (it == task_state.end()) {
                cout << "ERR\n";
            } else {
                global_time++;
                long long new_prio = it->second.first + d;
                long long new_elig = global_time;
                it->second = {new_prio, new_elig};
                entries.push({name, new_prio, new_elig});
                cout << "OK\n";
            }
        } else if (cmd == "COUNT") {
            cout << task_state.size() << "\n";
        }
    }
    
    return 0;
}
